"""Compare fixed DPLL, adaptive DPLL, and CDCL on DIMACS inputs.

Run after installing the project:
    python benchmarks/compare.py examples/sat_simple.cnf examples/unsat_branch.cnf
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

from indefinite_law import (
    CNF, SATStatus, solve_adaptive, solve_cdcl, solve_dpll,
    verify_assignment, verify_rup_proof, verify_unsat_proof,
)


def measure_dpll(label, formula, solve):
    started = perf_counter()
    result = solve(formula)
    elapsed = perf_counter() - started
    if result.status is SATStatus.SAT:
        certificate_verified = verify_assignment(formula, result.assignment)
    elif result.status is SATStatus.UNSAT:
        certificate_verified = verify_unsat_proof(formula, result.proof)
    else:
        certificate_verified = None
    return {
        "solver": label,
        "status": result.status.value,
        "seconds": elapsed,
        "stats": asdict(result.stats),
        "certificate_verified": certificate_verified,
    }


def measure_cdcl(formula, *, node_limit, restart_interval):
    started = perf_counter()
    result = solve_cdcl(
        formula, node_limit=node_limit, restart_interval=restart_interval
    )
    elapsed = perf_counter() - started
    if result.status is SATStatus.SAT:
        certificate_verified = verify_assignment(formula, result.assignment)
        proof_metrics = None
    elif result.status is SATStatus.UNSAT:
        certificate_verified = verify_rup_proof(formula, result.proof)
        proof = result.proof or ()
        proof_metrics = {
            "rup_steps": len(proof),
            "learned_literals": sum(len(clause) for clause in proof),
            "maximum_clause_width": max((len(clause) for clause in proof), default=0),
            "ends_with_empty_clause": bool(proof) and proof[-1] == (),
        }
    else:
        certificate_verified = None
        proof_metrics = None
    return {
        "solver": "cdcl:1-uip",
        "status": result.status.value,
        "seconds": elapsed,
        "stats": asdict(result.stats),
        "certificate_verified": certificate_verified,
        "proof_metrics": proof_metrics,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("formulas", nargs="+", type=Path, help="DIMACS CNF input files")
    parser.add_argument("--node-limit", type=int, default=None)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--restart-interval", type=int, default=None)
    args = parser.parse_args()

    reports = []
    for path in args.formulas:
        formula = CNF.from_file(path)
        reports.append({
            "formula": str(path),
            "variables": formula.num_variables,
            "clauses": len(formula.clauses),
            "runs": [
                measure_dpll(
                    "dpll:max_occurrence",
                    formula,
                    lambda value: solve_dpll(
                        value, variable_order="max_occurrence", node_limit=args.node_limit
                    ),
                ),
                measure_dpll(
                    "indefinite_law:adaptive",
                    formula,
                    lambda value: solve_adaptive(
                        value, seed=args.seed, node_limit=args.node_limit
                    ),
                ),
                measure_cdcl(
                    formula, node_limit=args.node_limit,
                    restart_interval=args.restart_interval,
                ),
            ],
        })
    print(json.dumps(reports, indent=2))


if __name__ == "__main__":
    main()
