# SAT Experimental Engine

## Purpose

The SAT laboratory is the first concrete domain in which to test the Indefinite Law's adaptive operator. It is deliberately a small, inspectable CNF/DPLL implementation—not an industrial SAT solver and not evidence for a polynomial-time solution to SAT.

## CNF representation and input

`indefinite_law.sat.CNF` stores a formula as a variable count and immutable clauses. Literals are non-zero signed integers: positive (v) means variable (v), negative (-v) means its negation. Variables are one-based.

The DIMACS parser supports comments, the `p cnf VARIABLES CLAUSES` header, clauses spanning lines, and empty clauses. It rejects malformed headers, out-of-range literals, missing terminating zeroes, and clause-count mismatches.

Example:

```text
p cnf 3 2
1 -2 0
2 3 -1 0
```

## Baseline: DPLL

`solve_dpll(cnf, variable_order=..., node_limit=...)` implements a deterministic DPLL search:

1. Repeatedly apply unit propagation.
2. If a clause is falsified, record a conflict.
3. If every clause is satisfied, return a complete assignment.
4. Otherwise choose an unassigned variable and recursively explore both FALSE and TRUE.
5. Return UNSAT only after both branches have been refuted.

Available fixed branching rules are `first`, `max_occurrence`, `shortest_clause`, and `balanced_occurrence`.

The solver returns one of three statuses:

- `SAT`: a complete assignment is included and checked against the original CNF.
- `UNSAT`: an exhaustive DPLL refutation tree is included and checked.
- `UNKNOWN`: a configured node budget was exhausted. This is not a negative answer.

## UNSAT certificate and checker

The proof is a recursive decision tree. A conflict leaf has the form:

```json
{"kind": "conflict", "clause": 2}
```

A branch node has the form:

```json
{
  "kind": "branch",
  "variable": 1,
  "false": {"kind": "conflict", "clause": 0},
  "true": {"kind": "conflict", "clause": 3}
}
```

Clause indices are zero-based. At each node, the checker independently re-runs unit propagation under the accumulated branch assignments. A conflict leaf is accepted only if the named clause is actually falsified after propagation. A branch node is accepted only for an unassigned variable and only when both child trees verify under the corresponding FALSE and TRUE assignments.

This certificate establishes that the particular formula is unsatisfiable, assuming the checker implementation is correct. It is not a compactness guarantee: the tree can be exponential in the input size. The proof checker is a small independent checking routine, but it shares the same CNF data model; further assurance should include differential checking against a separately maintained implementation or a standard proof format such as DRAT/LRAT.

## Adaptive operator experiment

`solve_adaptive(cnf, seed=..., temperature=..., node_limit=...)` uses the repository's `IndefiniteLaw` softmax policy to choose among three branch-variable heuristics at each nonterminal search node:

- maximum occurrence;
- shortest unresolved clause;
- balanced positive/negative occurrence.

The estimated gain/cost values are heuristic scores derived from the current residual formula. They are not exact entropy calculations or proofs of progress.

Crucially, the selected heuristic chooses only the next variable. DPLL still explores both truth values. Therefore the adaptive policy changes search order, not the logical search space or completeness argument. Randomized heuristic selection may change runtime and node count; it does not establish a worst-case polynomial bound.

The seed makes policy selection reproducible for a fixed Python/runtime version and identical input.

## Running experiments

Install the project and development dependencies:

```bash
python -m pip install -e ".[dev]"
pytest
```

Compare the fixed maximum-occurrence DPLL baseline with adaptive selection:

```bash
python benchmarks/compare.py examples/sat_simple.cnf examples/unsat_branch.cnf
```

Use `--node-limit N` to bound visited search nodes and `--seed N` to control the adaptive policy. The JSON report includes status, elapsed wall time, search nodes, decisions, propagations, conflicts, and policy-choice counts.

For meaningful experiments:
- compare identical CNF instances and resource limits;
- include satisfiable and unsatisfiable instances;
- use multiple seeds for adaptive runs;
- separate training/tuning instances from held-out evaluation instances;
- report medians and distributions, not only the best run;
- include formula size and structure, not only runtime;
- independently validate every SAT witness and UNSAT proof;
- treat timeout/node-budget exhaustion as UNKNOWN;
- compare against established solvers before making performance claims.

Toy examples validate correctness plumbing only. They do not establish a general speedup.

## Current limitations and next steps

This first engine does not yet implement CDCL, learned clauses, restart policies, watched literals, XOR reasoning, resolution/DRAT/LRAT proof production, parallel search, or a benchmark corpus. The recursive DPLL implementation is intended for small and medium experimental instances; exponential search and Python recursion/resource limits remain practical constraints.

Next work should add:
1. property-based and differential tests against an established SAT solver;
2. larger standard benchmark families and a reproducible results schema;
3. CDCL with a proof format whose checker is independently tested;
4. per-action predicted-versus-observed information/cost calibration;
5. ablation experiments comparing fixed, random, greedy, and adaptive policies.

No result from this laboratory should be described as proving (P=NP) or (P\ne NP).


## CDCL companion backend

A second backend is now available as solve_cdcl. It adds first-UIP conflict analysis, learned clauses, non-chronological backjumping, and optional geometric restarts. Its UNSAT proof is a deletion-free RUP trace checked by verify_rup_proof. This is not a full DRAT/LRAT implementation. See CDCL_EXPERIMENTS.md for the exact proof format, algorithm and limitations.
