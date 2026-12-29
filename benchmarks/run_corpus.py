"""Run watched CDCL against an independent PySAT/Glucose reference on a local CNF corpus."""
from __future__ import annotations

import argparse
import json
from hashlib import sha256
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

from indefinite_law import CNF, SATStatus, solve_cdcl, verify_assignment, verify_rup_proof


def run_manifest(manifest_path: Path, *, node_limit=None, restart_interval=None,
                 reduce_interval=None):
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema_version") != "1.0":
        raise ValueError("manifest schema_version must be 1.0")
    instances = manifest.get("instances")
    if not isinstance(instances, list) or not instances:
        raise ValueError("manifest must contain a non-empty instances list")

    reports = []
    for entry in instances:
        relative = Path(entry["path"])
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"instance path must stay inside corpus root: {relative}")
        path = (manifest_path.parent / relative).resolve()
        if not path.is_file():
            raise FileNotFoundError(path)
        formula = CNF.from_file(path)
        started = perf_counter()
        result = solve_cdcl(
            formula, node_limit=node_limit, restart_interval=restart_interval,
            reduce_interval=reduce_interval,
        )
        elapsed = perf_counter() - started

        pysat_clauses = [list(clause) for clause in formula.clauses]
        with Solver(name="g3", bootstrap_with=pysat_clauses) as reference:
            reference_sat = reference.solve()

        if result.status is SATStatus.SAT:
            certificate_verified = verify_assignment(formula, result.assignment)
            agrees = reference_sat is True
        elif result.status is SATStatus.UNSAT:
            certificate_verified = verify_rup_proof(formula, result.proof)
            agrees = reference_sat is False
        else:
            certificate_verified = None
            agrees = None

        reports.append({
            "path": str(relative),
            "source": entry.get("source"),
            "track": entry.get("track"),
            "sha256": sha256(path.read_bytes()).hexdigest(),
            "variables": formula.num_variables,
            "clauses": len(formula.clauses),
            "cdcl_status": result.status.value,
            "reference_solver": "PySAT Glucose3",
            "reference_status": "SAT" if reference_sat else "UNSAT",
            "differential_agreement": agrees,
            "certificate_verified": certificate_verified,
            "elapsed_seconds": elapsed,
            "stats": result.stats.__dict__,
        })
    return {
        "schema_version": "1.0",
        "solver": "indefinite-law watched-literal CDCL",
        "reference": "PySAT Glucose3",
        "limitations": [
            "UNKNOWN results are not counted as agreements or disagreements.",
            "The corpus and solver versions must be recorded for reproducibility.",
            "Finite benchmark performance is not a worst-case complexity proof.",
        ],
        "instances": reports,
        "summary": {
            "total": len(reports),
            "verified": sum(row["certificate_verified"] is True for row in reports),
            "differential_agreements": sum(row["differential_agreement"] is True for row in reports),
            "unknown": sum(row["cdcl_status"] == "UNKNOWN" for row in reports),
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--node-limit", type=int, default=None)
    parser.add_argument("--restart-interval", type=int, default=100)
    parser.add_argument("--reduce-interval", type=int, default=200)
    parser.add_argument("--output", type=Path, default=Path("artifacts/corpus-results.json"))
    args = parser.parse_args()
    report = run_manifest(
        args.manifest, node_limit=args.node_limit,
        restart_interval=args.restart_interval, reduce_interval=args.reduce_interval,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"], indent=2))
    failures = [row for row in report["instances"]
                if row["cdcl_status"] != "UNKNOWN"
                and (row["differential_agreement"] is not True
                     or row["certificate_verified"] is not True)]
    if failures:
        raise SystemExit(f"{len(failures)} corpus instance(s) failed differential/certificate checks")


if __name__ == "__main__":
    main()
