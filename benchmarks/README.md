# Benchmark harness

Compare fixed maximum-occurrence DPLL, adaptive DPLL, and watched-literal CDCL:

~~~bash
python benchmarks/compare.py examples/sat_simple.cnf examples/unsat_branch.cnf \
  --restart-interval 32 --reduce-interval 100 --proof-dir artifacts/drup
~~~

Optional controls:

- `--node-limit N` caps DPLL search nodes and CDCL decisions; exhaustion returns UNKNOWN.
- `--seed N` makes adaptive DPLL selection reproducible.
- `--restart-interval N` enables geometric CDCL restarts.
- `--reduce-interval N` triggers learned-clause database reduction.
- `--proof-dir DIR` writes locally verified DRUP traces for UNSAT results.
- `--drat-trim PATH` invokes an installed external `drat-trim` checker on each emitted proof. If the checker is unavailable, the report says so; it never claims external verification.

The CDCL report includes decisions, propagations, conflicts, learned clauses, backjumps, restarts, watched-literal checks, clause deletions, and activity bumps. For UNSAT it also reports RUP steps, learned literals, maximum clause width, and final-empty-clause confirmation.

Use multiple seeds for adaptive DPLL and compare distributions, not a single best run. Keep hardware, resource limits, and formula sets identical. The bundled formulas are tiny correctness smoke tests, not evidence of general performance gains.

For research-grade evaluation, use held-out SAT Competition benchmark instances, record solver versions and machine details, and cross-check exported RUP traces with an established external proof checker. Do not interpret lower runtime on toy examples as a worst-case complexity result.
