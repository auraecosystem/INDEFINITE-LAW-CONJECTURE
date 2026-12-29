"""P-vs-NP experiment workbench using the repository's checked CNF/DPLL engine."""
from __future__ import annotations
from dataclasses import asdict
from hashlib import sha256
import json, statistics, time
from pathlib import Path
from typing import Any
from .sat import CNF, SATStatus, solve_adaptive, solve_dpll, verify_assignment, verify_unsat_proof

DEFINITION = ("P is the class of decision languages decidable by a deterministic Turing "
"machine in polynomial time. NP is the class of decision languages whose YES instances "
"have polynomial-length certificates verifiable in deterministic polynomial time. "
"P versus NP asks whether P = NP.")
FORMULAE = {
 "polynomial_time": "T(n) = O(n^k), k constant independent of n",
 "np_verifier": "x in L iff exists y, |y| <= p(|x|), V(x,y)=1; V runs in polynomial time",
 "adaptive_score": "s_i = estimated_information_gain_i / estimated_cost_i",
 "softmax_policy": "Pr(a_i) = exp(s_i/tau) / sum_j exp(s_j/tau)",
 "information_gain": "IG = log2(N_before/N_after), only for exact finite counts",
 "evidence_hash": "h_i = SHA256(canonical_json(record_i) || h_(i-1))",
}

def _check(cnf: CNF, result: Any):
    if result.status is SATStatus.SAT:
        return verify_assignment(cnf, result.assignment or {}), "SAT witness checked against original CNF"
    if result.status is SATStatus.UNSAT:
        return verify_unsat_proof(cnf, result.proof), "exhaustive DPLL refutation tree checked"
    return None, "UNKNOWN: budget exhausted or unresolved; never infer UNSAT"

def _run(label, method, cnf, solver, seed=None):
    start=time.perf_counter(); result=solver(); elapsed=time.perf_counter()-start
    verified, evidence=_check(cnf,result)
    return {"strategy":label,"method":method,"seed":seed,"status":result.status.value,
            "verified":verified,"verification":evidence,"elapsed_seconds":elapsed,
            "stats":asdict(result.stats),"assignment":result.assignment,"proof":result.proof}

def analyze_cnf(cnf: CNF, *, seed=7, random_trials=12, node_limit=None, provenance=None):
    if random_trials < 1: raise ValueError("random_trials must be at least 1")
    deterministic=_run("deterministic","DPLL / maximum-occurrence branching",cnf,
        lambda:solve_dpll(cnf,variable_order="max_occurrence",node_limit=node_limit))
    trials=[_run("probabilistic_guess","seeded randomized Indefinite-Law softmax branching",cnf,
        lambda s=s:solve_adaptive(cnf,seed=s,node_limit=node_limit),seed=s)
        for s in range(seed,seed+random_trials)]
    valid=[r for r in [deterministic,*trials] if r["verified"] is True]
    best=min(valid,key=lambda r:(r["stats"]["nodes"],r["elapsed_seconds"]),default=None)
    if best is None:
        best_record={"strategy":"best_verified","method":"no verified candidate","status":"UNKNOWN",
            "verified":None,"verification":"No result passed certificate checking.","elapsed_seconds":0.0,
            "stats":{},"assignment":None,"proof":None}
    else:
        best_record={**best,"strategy":"best_verified","selected_from":best["strategy"],
                     "selected_seed":best.get("seed")}
    return {
      "schema_version":"1.0","definition":DEFINITION,
      "problem":{"type":"3-SAT","variables":cnf.num_variables,"clauses":len(cnf.clauses),
        "literal_count":sum(map(len,cnf.clauses)),
        "input_sha256":sha256(cnf.to_dimacs().encode()).hexdigest(),
        "provenance":provenance or {"origin":"user-supplied DIMACS instance",
          "creator":"not supplied","cause":"not inferable from CNF alone",
          "purpose":"benchmark SAT solving and certificate verification"}},
      "mathematical_model":{"input_size":"n = encoded DIMACS input length",
        "verification":"O(total literal occurrences) for a complete assignment",
        "worst_case_search":"DPLL may require exponential time; no polynomial bound is claimed",
        "formulae":FORMULAE,
        "adaptive_policy_note":"heuristic variable ordering only; DPLL still explores both truth values"},
      "three_solutions":{"deterministic":deterministic,
        "probabilistic_guess":{"strategy":"probabilistic_guess","method":"independent seeded adaptive runs",
          "trials":trials,"verified_trials":sum(r["verified"] is True for r in trials),
          "success_rate":sum(r["verified"] is True for r in trials)/len(trials),
          "median_seconds":statistics.median(r["elapsed_seconds"] for r in trials)},
        "best_verified":best_record},
      "interpretation":{"p_vs_np_status":"OPEN",
        "conclusion":"Finite-instance results are evidence about these runs only, not a proof of P=NP or P!=NP.",
        "p_equals_np_requirement":"A deterministic polynomial-time algorithm for an NP-complete problem, with correctness and a worst-case polynomial bound for every input.",
        "p_not_equals_np_requirement":"A rigorous superpolynomial lower bound for an NP problem against all deterministic polynomial-time algorithms in the standard model."}}

def _write_svg(report, path):
    runs=[report["three_solutions"]["deterministic"],
          *sorted(report["three_solutions"]["probabilistic_guess"]["trials"],
                  key=lambda x:x["elapsed_seconds"])[:5],
          report["three_solutions"]["best_verified"]]
    max_time=max((r["elapsed_seconds"] for r in runs),default=1) or 1
    height=150+55*len(runs)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="980" height="{height}" viewBox="0 0 980 {height}">',
      '<rect width="100%" height="100%" fill="#0b1220"/>',
      '<text x="28" y="38" fill="#f8fafc" font-size="24" font-family="sans-serif">INDEFINITE LAW · P vs NP evidence</text>',
      f'<text x="28" y="66" fill="#a7b4c8" font-size="13" font-family="sans-serif">3-SAT · {report["problem"]["variables"]} variables · {report["problem"]["clauses"]} clauses</text>']
    y=110
    for r in runs:
      status="VERIFIED" if r.get("verified") is True else str(r.get("status","UNKNOWN"))
      label=r["strategy"].replace("_"," ").title()
      bar=470*r["elapsed_seconds"]/max_time
      parts += [f'<text x="28" y="{y}" fill="#e5e7eb" font-size="14" font-family="sans-serif">{label} · {status}</text>',
        f'<rect x="350" y="{y-15}" width="470" height="17" rx="8" fill="#243247"/>',
        f'<rect x="350" y="{y-15}" width="{max(2,bar):.2f}" height="17" rx="8" fill="#38bdf8"/>',
        f'<text x="830" y="{y}" fill="#cbd5e1" font-size="12" font-family="sans-serif">{r["elapsed_seconds"]:.6f}s</text>']
      y+=55
    parts.append(f'<text x="28" y="{height-18}" fill="#94a3b8" font-size="12" font-family="sans-serif">Hardware-dependent timing; not a complexity proof.</text></svg>')
    path.write_text("\n".join(parts),encoding="utf-8")

def write_evidence(report, output_dir):
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    report_path=out/"pvsnp_report.json"
    report_path.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    ledger=out/"evidence.jsonl"; previous=None
    if ledger.exists():
      lines=[x for x in ledger.read_text(encoding="utf-8").splitlines() if x.strip()]
      if lines: previous=json.loads(lines[-1]).get("chain_hash")
    record={"previous_hash":previous,"report_sha256":sha256(report_path.read_bytes()).hexdigest(),
      "input_sha256":report["problem"]["input_sha256"],"status":report["interpretation"]["p_vs_np_status"]}
    digest=sha256(json.dumps(record,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    record["chain_hash"]=digest
    with ledger.open("a",encoding="utf-8") as stream: stream.write(json.dumps(record,sort_keys=True)+"\n")
    mmd=out/"pvsnp_pipeline.mmd"
    mmd.write_text("""flowchart TD
 A[DIMACS input] --> B[Root and component analysis]
 B --> C[Classify SAT decision instance]
 C --> D[Deterministic DPLL]
 C --> E[Probabilistic seeded adaptive search]
 D --> F[Independent certificate verification]
 E --> F
 F --> G{Verified?}
 G -->|Yes| H[Best verified portfolio]
 G -->|No or UNKNOWN| I[Preserve uncertainty]
 H --> J[JSON evidence and SHA-256 chain]
 I --> J
 J --> K[SVG experiment chart]
 K --> L[Human review and reproducible rerun]
""",encoding="utf-8")
    svg=out/"pvsnp_evidence.svg"; _write_svg(report,svg)
    return {"report":str(report_path),"ledger":str(ledger),"mermaid":str(mmd),"svg":str(svg)}
