# Benchmark harness

Run the three SAT approaches against the same DIMACS inputs:

~~~bash
python benchmarks/compare.py examples/sat_simple.cnf examples/unsat_branch.cnf
~~~

The harness compares fixed maximum-occurrence DPLL, adaptive DPLL, and CDCL with first-UIP learning. Optional controls:

- --node-limit N caps DPLL search nodes and CDCL decisions; exhausted budgets report UNKNOWN.
- --seed N makes adaptive DPLL selection reproducible.
- --restart-interval N enables CDCL geometric restarts, with the interval doubling after each restart.

Every SAT assignment and UNSAT certificate is checked before the report marks it verified. CDCL reports include learned-clause, backjump and restart counts. For UNSAT, proof metrics include RUP steps, total learned literals, maximum clause width, and confirmation that the trace ends with the empty clause.

Use multiple seeds for adaptive DPLL and compare distributions, not a single best run. Keep hardware, resource limits, and formula sets identical. The bundled formulas are tiny correctness smoke tests, not evidence of general performance gains.

For research-grade evaluation, add held-out SAT Competition benchmark instances, record solver versions and machine details, and cross-check RUP traces with an established external proof checker. Do not interpret a shorter proof trace or lower runtime on toy examples as a worst-case complexity result.
