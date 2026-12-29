# SAT benchmark harness

Install the package from the repository root:

```bash
python -m pip install -e ".[dev]"
```

Run the fixed DPLL baseline and adaptive branch-policy solver on the same DIMACS files:

```bash
python benchmarks/compare.py examples/sat_simple.cnf examples/unsat_branch.cnf
```

Optional controls:

- `--node-limit N`: stop after N visited search nodes. Exhaustion is reported as `UNKNOWN`, never `UNSAT`.
- `--seed N`: make adaptive policy choices reproducible.

The harness reports wall-clock time, search nodes, decisions, propagations, conflicts, and adaptive policy-choice counts. Small toy examples validate plumbing; they are not evidence of general performance. Use larger, held-out SAT benchmark suites and repeated seeds before making empirical claims.
