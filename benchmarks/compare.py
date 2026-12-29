"""Compare fixed DPLL branching with adaptive Indefinite Law selection.

Run after installing the project:
    python benchmarks/compare.py examples/sat_simple.cnf examples/unsat_branch.cnf
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

from indefinite_law import CNF, solve_adaptive, solve_dpll, verify_assignment, verify_unsat_proof


def measure(label, formula, solve):
    started = perf_counter()
    result = solve(formula)
    elapsed = perf_counter() - started
    if result.status.value == "SAT":
        certificate_verified = verify_assignment(formula, result.assignment)
    elif result.status.value == "UNSAT":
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("formulas", nargs="+", type=Path, help="DIMACS CNF input files")
    parser.add_argument("--node-limit", type=int, default=None)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    reports = []
    for path in args.formulas:
        formula = CNF.from_file(path)
        reports.append({
            "formula": str(path),
            "variables": formula.num_variables,
            "clauses": len(formula.clauses),
            "runs": [
                measure(
                    "dpll:max_occurrence",
                    formula,
                    lambda value: solve_dpll(value, variable_order="max_occurrence", node_limit=args.node_limit),
                ),
                measure(
                    "indefinite_law:adaptive",
                    formula,
                    lambda value: solve_adaptive(value, seed=args.seed, node_limit=args.node_limit),
                ),
            ],
        })
    print(json.dumps(reports, indent=2))


if __name__ == "__main__":
    main()
