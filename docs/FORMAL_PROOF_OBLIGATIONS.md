# Indefinite-Law Conjecture: Formal Proof Obligations

## Status and notation

This document states proof obligations for treating the Indefinite-Law Conjecture (ILC) as a derivation calculus D for a language L subset {0,1}*. A derivation pi is a finite encoded object, and V_D(x, pi) is a deterministic verifier.

## 1. Three obligations

### 1.1 Soundness

For every input x and derivation pi:
V_D(x, pi) = 1 implies x is in L.

No accepted derivation may certify a false positive. This is a universal statement, not a property established by a finite test corpus.

### 1.2 Completeness

For every x in L, there exists pi such that V_D(x, pi) = 1.

Every YES-instance has an accepted derivation. Completeness alone gives no bound on proof size or construction time.

### 1.3 Polynomially bounded, efficiently verifiable derivations

There must be a polynomial p such that every x in L has an accepted pi with |pi| <= p(|x|), and the deterministic verifier runs in time polynomial in |x| + |pi|. Since proof length is polynomially bounded, verification is then polynomial in input length.

For a fixed language, soundness, completeness, polynomially bounded proofs, and polynomial-time verification describe an NP-style certificate system. They do not imply P = NP: a short proof may be difficult to find. To derive L in P, one additionally needs a uniform deterministic polynomial-time proof-search algorithm (or another polynomial-time decision algorithm) that always finds a proof on YES instances and correctly rejects NO instances. If this held for every language in NP, then P = NP.

## 2. Complement asymmetry

A polynomially bounded, sound and complete certificate system for L places L in NP. A corresponding system for the complement L-bar places L-bar in NP, hence L in coNP.

If every language in NP has a uniform, polynomially verifiable dual refutation system for its NO-instances, then NP subset coNP. Taking complements gives the reverse inclusion, so NP = coNP. The polynomial hierarchy then collapses to NP. For an NP-complete language such as SAT, polynomially bounded and efficiently verifiable UNSAT certificates would already imply NP = coNP.

A calculus that only supplies YES-certificates has no such consequence. A timeout, exhausted budget, failed heuristic, or missing witness is not a refutation.

## 3. Rule-schema leakage and hidden oracles

Every rule schema must expose its side conditions. If a rule is accepted only after checking predicate Q(x, theta), then the cost and complexity of deciding Q belong to the verifier. Hiding a hard, undecidable, or oracle-provided side condition inside a primitive rule does not make the calculus efficient.

A valid polynomial-boundedness claim must account for encoding and validating rule instances; generating candidate rules and substitutions; checking side conditions; constructing and checking intermediate objects; memory and bit complexity of arithmetic; and total proof length, not merely the number of displayed inference steps.

Non-uniform advice or input-size-specific lookup tables must be identified explicitly. A family of small-instance tables is not a uniform polynomial-time algorithm.

## 4. What an adaptive operator must prove

For an ILC transition X_i -> X_(i+1), the operator must state:
1. Representation invariants and encoding-size bounds.
2. Answer preservation, or a sound proof of the direction actually used.
3. A well-founded progress measure with a proven decrease condition. An estimated information score is not a proof of decrease.
4. Bounded control overhead: candidate generation, scoring, random sampling, feedback and validation are charged.
5. A termination bound on transition count and cost per transition.
6. Terminal correctness: YES includes a verified witness; NO includes a sound refutation; resource exhaustion returns UNKNOWN.

A softmax choice among heuristics changes search order. It does not establish useful progress or polynomial total work.

## 5. Relativization and oracle isolation

Baker-Gill-Solovay establishes that there are oracles A and B for which P^A = NP^A and P^B != NP^B. A finite harness can test that oracle lookups are explicitly parameterized and do not silently leak into ordinary computations; it cannot reproduce or prove the asymptotic theorem.

A hard-coded finite table can be a useful fixture, but it is not evidence for a uniform algorithm.

## 6. Finite Scheme harness: scope and limitations

The companion scheme/test-harness.scm models explicit language records with a verifier and certificate-length bound; cooperative fuel accounting with exhaustion reported as indeterminate; finite checks of reduction membership equivalence; witness mapping and verification for supplied examples; and explicit oracle fixtures isolated from ordinary verifier calls.

Fuel is cooperative: verifier code must call the supplied consume! procedure. It cannot preempt a non-cooperative infinite loop; use an operating-system process timeout for untrusted computations. The harness checks finitely many supplied strings and certificates. It cannot prove asymptotic polynomial bounds, NP-hardness, P-versus-NP separation, or a general Karp reduction. It also cannot rule out non-uniform advice unless experiment construction rules forbid it.

## 7. Barrier-aware research directions

| Direction | Potential leverage | Main limitation |
|---|---|---|
| Algebraic complexity / GCT | Geometric and representation-theoretic structure beyond basic relativizing arguments | Translating algebraic lower bounds to Boolean circuit lower bounds remains difficult |
| Algorithmic method (Williams) | Algorithm-to-lower-bound connections can evade known natural-proof and relativization barriers in suitable settings | Existing results do not directly yield P != NP |
| Communication complexity and lifting | Transfers query/communication lower bounds to restricted circuit models | Strong enough lifting for unrestricted NP computations is missing |
| Meta-complexity / MCSP | Studies the complexity of recognizing small descriptions and circuits | Hardness and completeness results are delicate; some routes interact with PH assumptions |
| Proof complexity | Lower bounds on proof systems constrain proof length and can imply circuit lower bounds in specific settings | Strong systems such as Extended Frege and IPS remain difficult; implications must be stated system-by-system |

No technique should be described as simply evading a barrier in full generality. Relativization, natural proofs, and algebrization are barriers to broad classes of proof techniques, not universal impossibility theorems.

## 8. Testable next obligations

1. Specify one exact language and one concrete rule grammar.
2. Give a machine-checkable encoding of every rule and side condition.
3. Prove soundness by induction on derivation length.
4. Prove completeness by constructing derivations for all YES instances.
5. Establish a polynomial upper bound on proof length and verifier bit complexity.
6. Analyze proof-search separately from proof verification.
7. Specify a dual refutation system before claiming any NP/coNP consequence.
8. Prove a uniform reduction theorem rather than sampling finitely many examples.
9. Separate relativized, non-uniform, randomized, and ordinary uniform claims.

Until these obligations are discharged, ILC remains a research conjecture and experimental architecture, not a proof of P = NP or P != NP.
