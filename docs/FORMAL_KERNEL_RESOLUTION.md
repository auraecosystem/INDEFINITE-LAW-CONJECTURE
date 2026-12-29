# ILC Formal Kernel: Resolution Certificate Format

## Scope

This module adds a deterministic checker for propositional resolution
refutations. It is deliberately separate from adaptive search and solver
heuristics. The checker validates a supplied proof; it does not discover a
proof, prove a polynomial proof-size bound, or solve arbitrary SAT in
polynomial time.

## Encoding

A CNF formula supplies the initial clause sequence. Clause references are
zero-based. Initial clauses occupy indices 0 through m - 1. Each derived
clause is appended and receives the next index.

A resolution step is the triple (left, right, pivot), where pivot is a
positive variable index. The left parent must contain the positive literal
pivot, and the right parent must contain -pivot. The derived clause is the
canonicalized union of the remaining literals:

    Res(C,D,p) = (C without p) union (D without -p).

A proof is a finite sequence of such steps plus a reference to its final
clause. It is accepted exactly when every step cites only earlier clauses,
every pivot condition holds, every derived clause is the prescribed resolvent,
and the referenced final clause is empty.

## Soundness argument

Assume the initial CNF clauses are jointly satisfiable by an assignment.
For any accepted resolution step, if both parent clauses are true under that
assignment, the resolvent must also be true: if every non-pivot literal in
both parents were false, the left parent would force the pivot true and the
right parent would force it false. Therefore no satisfying assignment of the
parents can falsify their resolvent.

By induction over the finite sequence of checked steps, every satisfying
assignment of the initial clauses satisfies every derived clause. If the
checker accepts, the final clause is empty, and no assignment can satisfy it.
Thus the initial CNF is unsatisfiable. This is a soundness argument for this
proof format, not a completeness or efficiency theorem.

## Complexity accounting

The checker performs a bounded sequence of deterministic clause operations.
Its work depends on the total number of literals in the input and proof,
including canonicalization. The optional max_steps limit rejects proofs whose
number of inference steps exceeds the supplied budget. A production caller
must also impose an input-byte or total-literal limit before parsing untrusted
proof data.

Resolution refutation is complete for propositional CNF unsatisfiability, but
general resolution proofs can be exponentially large. This checker therefore
does not establish a polynomial certificate bound for UNSAT, nor does it
provide a polynomial-time proof constructor.

## Public API

- ResolutionStep(left, right, pivot)
- ResolutionProof(steps, final_clause_index)
- verify_resolution_proof(cnf, proof, max_steps=None)

Malformed proof objects return False; invalid step objects fail at
construction. Resource exhaustion or a rejected proof must never be reported
as a verified UNSAT result.
