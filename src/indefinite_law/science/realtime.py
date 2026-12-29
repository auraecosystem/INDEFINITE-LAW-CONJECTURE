"""Optional FastAPI WebSocket server. Install with indefinite-law[realtime]."""
import json
from time import perf_counter
from fastapi import FastAPI,WebSocket,WebSocketDisconnect
from .math_engine import evaluate_expression,solve_equations
from .physics import kinetic_energy,potential_energy,force,vector_angle
from .chemistry import parse_formula,balance_reaction
from .quantum import zero_state,apply_gate,apply_cnot,probabilities,measure
from dataclasses import asdict
from indefinite_law.sat import CNF, SATStatus, solve_dpll, solve_adaptive, verify_assignment, verify_unsat_proof
from indefinite_law.cdcl import solve_cdcl, verify_rup_proof
from .teacher import AITeacher
from ..experiments.records import build_engine_record
app=FastAPI(title="Aura Scientific Lab",version="0.2.0")
teacher=AITeacher()
def _pairs(values): return [[x.real,x.imag] for x in values]
def _dispatch_result(m):
    domain=m.get("type")
    if domain=="math":
        result=evaluate_expression(m["expression"],m.get("variables")); t=teacher.teach(domain,m["expression"],result)
    elif domain=="equations":
        result=solve_equations(m["equations"],m["variables"]); t={"explanation":"Exact symbolic solution mapping; inspect for free variables and assumptions."}
    elif domain=="physics":
        op=m.get("operation")
        if op=="kinetic_energy": result={"kinetic_energy_j":kinetic_energy(m["mass_kg"],m["velocity_m_s"])}
        elif op=="potential_energy": result={"potential_energy_j":potential_energy(m["mass_kg"],m["height_m"],m.get("gravity_m_s2",9.80665))}
        elif op=="force": result={"force_n":force(m["mass_kg"],m["acceleration_m_s2"])}
        elif op=="vector_angle": result={"angle_rad":vector_angle(m["a"],m["b"])}
        else: raise ValueError("unsupported physics operation")
        t=teacher.teach(domain,op,result)
    elif domain=="chemistry":
        op=m.get("operation")
        if op=="parse_formula": result=parse_formula(m["formula"])
        elif op=="balance": result=balance_reaction(m["reactants"],m["products"])
        else: raise ValueError("unsupported chemistry operation")
        t=teacher.teach(domain,op,result)
    elif domain=="sat":
        cnf = CNF.from_dimacs(m["dimacs"])
        solver_name = m.get("solver", "adaptive")
        seed = m.get("seed", 0)
        node_limit = m.get("node_limit", 10000)
        if solver_name == "dpll":
            solved = solve_dpll(cnf, variable_order=m.get("variable_order", "max_occurrence"), node_limit=node_limit)
        elif solver_name == "adaptive":
            solved = solve_adaptive(cnf, seed=seed, temperature=m.get("temperature", 0.8), node_limit=node_limit)
        elif solver_name == "cdcl":
            solved = solve_cdcl(cnf, node_limit=node_limit, restart_interval=m.get("restart_interval"))
        else:
            raise ValueError("solver must be dpll, adaptive, or cdcl")
        certificate_verified = False
        if solved.status is SATStatus.SAT:
            certificate_verified = verify_assignment(cnf, solved.assignment or {})
        elif solved.status is SATStatus.UNSAT:
            if solver_name == "cdcl":
                certificate_verified = verify_rup_proof(cnf, solved.proof)
            else:
                certificate_verified = verify_unsat_proof(cnf, solved.proof)
        if solved.status is not SATStatus.UNKNOWN and not certificate_verified:
            raise RuntimeError("SAT solver returned a result whose certificate failed independent verification")
        result = {
            "status": solved.status.value,
            "assignment": solved.assignment,
            "proof": solved.proof,
            "stats": asdict(solved.stats),
            "reason": solved.reason,
            "solver": solver_name,
            "certificate_verified": certificate_verified,
            "certificate_type": "assignment" if solved.status is SATStatus.SAT else ("rup_trace" if solver_name == "cdcl" else "dpll_refutation") if solved.status is SATStatus.UNSAT else None,
        }
        t = {
            "explanation": f"{solver_name.upper()} completed with status {solved.status.value}.",
            "result_interpretation": "A SAT witness or UNSAT refutation was independently checked in-process." if certificate_verified else "No certificate was produced; the result is inconclusive.",
            "limitations": "This is a bounded research solver. UNKNOWN means the configured decision/node budget was reached; it is not UNSAT.",
        }
    elif domain=="quantum":
        state=zero_state(m.get("num_qubits",1))
        for g in m.get("gates",[]):
            state=apply_cnot(state,g["control"],g["target"]) if g["name"]=="CNOT" else apply_gate(state,g["name"],g.get("qubit",0))
        result={"num_qubits":state.num_qubits,"amplitudes":_pairs(state.amplitudes),"probabilities":probabilities(state)}
        if m.get("measure"):
            measured=measure(state,m.get("seed")); measured["collapsed_state"]=_pairs(measured["collapsed_state"]); result["measurement"]=measured
        t=teacher.teach(domain,"Explain the circuit",result)
    else: raise ValueError("unsupported request type")
    return {"type":domain,"result":result,"teacher":t}
@app.get("/health")
async def health(): return {"status":"ok","service":"Aura Scientific Lab"}
@app.websocket("/ws")
async def ws(socket:WebSocket):
    await socket.accept()
    try:
        while True:
            message = None
            started = None
            try:
                raw_message = await socket.receive_text()
                started = perf_counter()
                message=json.loads(raw_message)
                if not isinstance(message,dict): raise ValueError("request must be a JSON object")
                response = dispatch(message)
                response["request_id"] = message.get("request_id")
                response["runtime_ms"] = round((perf_counter() - started) * 1000, 3)
            except Exception as exc:
                response = {
                    "type": "error",
                    "error": str(exc),
                    "request_id": message.get("request_id") if isinstance(message, dict) else None,
                    "request_type": message.get("type") if isinstance(message, dict) else None,
                    "runtime_ms": round((perf_counter() - started) * 1000, 3) if started is not None else None,
                }
            await socket.send_json(response)
    except WebSocketDisconnect: return


def dispatch(m):
    """Dispatch one request and attach a portable record to every successful run."""
    started = perf_counter()
    response = _dispatch_result(m)
    runtime_ms = (perf_counter() - started) * 1000.0
    response["experiment_record"] = build_engine_record(
        m, response["result"], runtime_ms=runtime_ms
    )
    return response
