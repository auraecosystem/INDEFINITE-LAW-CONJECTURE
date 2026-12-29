# CDCL Experimental Engine

## Scope

The repository contains a compact experimental CDCL backend alongside DPLL. The current implementation adds watched-literal propagation, VSIDS-style activity, phase saving, first-UIP conflict analysis, non-chronological backjumping, optional geometric restarts, and learned-clause reduction. It remains a research prototype, not a production SAT solver.

## Watched-literal propagation

Each non-unit clause watches two literals. When a watched literal becomes false, propagation scans only that literal's watch list. It attempts to move the watch to another literal that is not false. If no replacement exists, the other watched literal either satisfies the clause, becomes a unit implication, or establishes a conflict. Unit clauses are enqueued at decision level zero.

The implementation records watched-literal checks and propagation counts. The watch data structure uses Python sets and lists; it is designed for clarity and correctness experiments rather than maximum throughput.

## Branching and activity

Variables encountered during conflict analysis receive activity bumps. The activity increment is divided by the configured decay factor after each conflict, giving frequently relevant variables priority over time. Ties use current unresolved occurrence counts and then variable index. The solver saves the last assigned phase when backtracking and reuses it on the next decision.

This is a VSIDS-style heuristic, not a claim of exact equivalence with MiniSat/Glucose implementations. The activity model and phase policy are configurable only through the exposed decay and initial-polarity arguments.

## Learned-clause database reduction

Set `reduce_interval` to trigger periodic reductions after learned-clause additions. Original input clauses and currently locked reason clauses are never removed. Eligible learned clauses are ranked by literal-block distance (LBD) and width; the weaker half is removed from the active search database. The full RUP proof trace is retained independently, so deleting a search clause does not delete its derivation from the certificate.

## UNSAT proof trace and external checker

The solver emits a deletion-free RUP trace. Each learned clause is a RUP consequence of the original CNF plus previous proof additions. The final proof addition is the empty clause.

The API supports:
- `export_drup_proof`: serialize a trace as zero-terminated DRUP lines;
- `parse_drup_proof` and `verify_drup_text`: parse and independently replay a DRUP text trace;
- `write_drup_proof`: validate and write a proof file;
- `run_external_drat_trim`: optionally invoke an installed `drat-trim` binary.

External checking is not bundled or assumed. If the executable is absent, the result is `available=false, verified=null`; this must not be reported as a pass. When available, the checker is run without a shell, with a timeout, and its exit status and bounded output are recorded. This is DRUP/RUP interoperability, not full DRAT or LRAT support.

## Usage

~~~python
from indefinite_law import CNF, SATStatus, solve_cdcl, verify_rup_proof

formula = CNF(2, ((1, 2), (1, -2), (-1, 2), (-1, -2)))
result = solve_cdcl(formula, restart_interval=32, reduce_interval=100)
if result.status is SATStatus.UNSAT:
    assert verify_rup_proof(formula, result.proof)
~~~

Export a proof for an external checker:

~~~python
from indefinite_law import write_drup_proof, run_external_drat_trim

proof_file = write_drup_proof(formula, result.proof, "artifacts/formula.drup")
external = run_external_drat_trim("formula.cnf", proof_file)
print(external)
~~~

A decision budget returns UNKNOWN, never UNSAT. CDCLStats records decisions, propagations, conflicts, learned clauses, backjumps, restarts, maximum decision level, watched-literal checks, clause deletions, maximum active clauses, and activity bumps.

## Complexity and limitations

Watched literals reduce unnecessary propagation scans in practice, but do not change the worst-case exponential complexity of DPLL/CDCL search. VSIDS and restarts are heuristics. Learned clauses may grow large, and proof traces may be exponential. Clause reduction trades memory for future propagation strength; it does not reduce the already emitted proof trace.

The implementation still omits clause minimization, sophisticated activity rescaling, preprocessing, inprocessing, XOR reasoning, parallel search, and full DRAT/LRAT proof systems. Use established SAT Competition instances and independent solver/checker implementations before making broad performance claims. P versus NP remains open.


## Independent differential testing and benchmark corpus

The optional `verification` dependency group installs PySAT. The tests compare CDCL decisions against Glucose3 on seeded small formulas, then separately verify every local SAT witness or RUP UNSAT proof. The corpus runner at `benchmarks/run_corpus.py` repeats this process for manifest-listed DIMACS files and records source metadata and SHA-256 hashes.

The CI manifest contains only two small repository fixtures. It proves that the harness runs and catches disagreement on those examples; it is not a representative SAT Competition benchmark. Add licensed, held-out instances before drawing performance conclusions.
