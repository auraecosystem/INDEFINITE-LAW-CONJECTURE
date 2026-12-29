# CDCL Experimental Engine

## Scope

The repository contains a CDCL backend, solve_cdcl, alongside the original DPLL implementation. It is a compact Python research implementation using full-clause scans for propagation, not a production SAT solver.

## Algorithm

The implementation includes:

1. Unit propagation over original and learned clauses.
2. Decision-level tracking and an implication trail.
3. First-UIP conflict analysis using resolution over reason clauses.
4. Learned asserting clauses.
5. Non-chronological backtracking to the highest decision level among the learned clause's non-asserting literals.
6. Optional geometric restarts. The initial conflict interval doubles after each restart; learned clauses are retained.
7. A decision budget that returns UNKNOWN, never UNSAT.

The branch heuristic is deterministic maximum occurrence over unresolved original clauses, with configurable initial polarity. Watched literals, VSIDS/activity decay, phase saving, clause deletion, preprocessing, XOR reasoning, and parallel search are not implemented.

## UNSAT proof trace

Each learned clause is checked as RUP (reverse unit propagation): temporarily assume the negation of every literal in the proposed clause, then run unit propagation against the original CNF and all earlier additions. The step is valid only if propagation reaches a contradiction.

For an UNSAT result, the final addition must be the empty clause. The exported verify_rup_proof independently replays every RUP step. This is a DRUP-style, deletion-free RUP trace; it is not a full DRAT or LRAT implementation and does not support RAT additions or deletion records.

The checker and solver are separate routines, but they share the immutable CNF representation and Python runtime. For stronger assurance, cross-check traces with an established external proof checker and differential-test solver results against independent SAT implementations.

## Reproducible usage

~~~python
from indefinite_law import CNF, SATStatus, solve_cdcl, verify_rup_proof

formula = CNF(2, ((1, 2), (1, -2), (-1, 2), (-1, -2)))
result = solve_cdcl(formula, restart_interval=32)
if result.status is SATStatus.UNSAT:
    assert verify_rup_proof(formula, result.proof)
~~~

Use node_limit to cap decisions. Use restart_interval to enable restarts; the interval grows geometrically. CDCLStats reports decisions, propagations, conflicts, learned clauses, backjumps, restarts, and maximum decision level.

## Numerical correction

The shared information-gain function uses high-precision decimal arithmetic for near-equal large integer counts. A short alternating series preserves tiny ratios such as 2 / 10**324 without losing them when adding them to Decimal(1). The final result is a Python float, so values below the representable subnormal range necessarily round to zero.

## Research boundary

CDCL is a complete SAT-search method when run without a resource limit, but this implementation does not establish a polynomial worst-case bound. Learned clauses can grow substantially; RUP trace length and checking cost must be counted. Better branch ordering, adaptive policies, and restarts can improve empirical performance without implying P = NP. The P-versus-NP question remains open.
