# Indefinite Law Conjecture — Consolidated Research Documentation

> **Status:** research hypothesis and experimental framework. This document separates definitions, mathematical consequences, implementation choices, and open conjectures. Nothing here proves that P = NP, that P != NP, or that arbitrary SAT instances can be solved in polynomial time.

## 1. Executive overview

The **Indefinite Law Conjecture (ILC)** is a proposed adaptive problem-solving principle. Its central operator is written *. At a high level, * repeatedly examines a problem state, selects a transformation or method, applies it, validates the result, records feedback, and updates the next decision.

The intended intuition is that a solver should not commit permanently to one method. It should adapt its choice of operation as its knowledge and the unresolved structure of the problem change. Candidate operations may include simplification, decomposition, propagation, deduction, search, verification, learning, or combinations of these.

This is a research direction, not yet a theorem. To become a mathematical law, the proposal needs precise definitions, explicit assumptions, soundness and completeness proofs, and a complexity analysis that charges every operation—including choosing and validating a method.

The repository implements general state-transition and adaptive-selection primitives plus a small CNF/DPLL SAT laboratory. The SAT engine produces checkable witnesses and exhaustive DPLL refutation trees for the instances it solves, but it is not an industrial solver and it establishes no polynomial-time bound.

## 2. The computational complexity setting

### 2.1 Decision problems and input size

A decision problem is a set of finite strings L subset {0,1}*. An algorithm decides L if it returns YES exactly for inputs in L, and NO otherwise.

Let n = |x| be the encoded input length. Complexity is measured as a function of n, under a specified computational model (normally a deterministic or nondeterministic Turing machine, with reasonable machine models related by polynomial simulation).

A runtime is polynomial if it is bounded by O(n^k) for some constant k independent of the input.

### 2.2 The classes P and NP

- **P** is the class of decision problems decidable by a deterministic algorithm in polynomial time.
- **NP** is the class of decision problems for which YES instances have certificates of polynomial length that a deterministic verifier can check in polynomial time. Equivalently, NP is the class decidable by a nondeterministic Turing machine in polynomial time.

The certificate definition is especially useful for understanding SAT: a satisfying variable assignment is a compact witness that can be checked efficiently.

### 2.3 Why P is a subset of NP

Every problem in P is also in NP.

Suppose a deterministic polynomial-time algorithm A(x) decides a language L. Construct an NP verifier V(x,w) that simply runs A(x) and ignores the certificate w. It accepts exactly when A(x) accepts. The verifier runs in polynomial time, and the empty certificate is sufficient.

Therefore:

P subseteq NP.

This inclusion is a theorem. It does not establish whether the inclusion is strict.

### 2.4 SAT and polynomial verification

A Boolean formula in conjunctive normal form (CNF) is a conjunction of clauses; each clause is a disjunction of literals. SAT asks whether there exists an assignment of truth values to variables that makes the formula true.

For a formula F and a proposed assignment a, verification consists of evaluating the literals and clauses and checking that every clause is satisfied. This takes time polynomial in the encoded formula size.

Thus SAT belongs to NP.

SAT is also NP-complete: every language in NP can be reduced to SAT by a polynomial-time many-one reduction (the Cook–Levin theorem). Consequently, a deterministic polynomial-time SAT algorithm would imply P = NP.

A SAT witness is an assignment. A NO answer is more demanding: a solver must establish that no satisfying assignment exists. A failed search, timeout, or absence of a found witness is not an UNSAT proof.

### 2.5 The unresolved P versus NP question

The question P =? NP remains open. Neither P = NP nor P != NP is currently established by accepted mathematical proof.

The statement P subseteq NP is known. The strict statement P subsetneq NP is unproved. The notation N != NP is not the standard way to express the P-versus-NP question: N commonly denotes the natural numbers, whereas NP is a complexity class. Use P != NP when referring to the unresolved separation conjecture.

## 3. The proposed operator *

### 3.1 Informal meaning

The operator * represents an adaptive control loop over a set of candidate operations. It is not assumed to be a primitive operation with free computational power. It must be implemented by an algorithm whose own runtime and memory use are counted.

A conceptual cycle is:

1. Observe the current problem state.
2. Generate or retrieve candidate actions.
3. Estimate each action's expected information gain and cost.
4. Select an action, possibly probabilistically.
5. Apply the action to produce a candidate next state.
6. Validate the transition and its preservation of the original decision problem.
7. Accept the transition only if the required checks pass.
8. Record knowledge and feedback; repeat until a justified terminal result is reached.

In compact notation:

X_(i+1) = *(X_i, A(X_i), V),

where X_i is the current state, A(X_i) is the candidate-action set, and V is a problem-specific validator. This notation describes the proposed control process; it does not by itself establish a runtime bound or a correctness theorem.

### 3.2 State model

A conceptual state is:

X_i = (Phi_i, W_i, M_i, T_i, S_i, K_i, F_i).

The components are intended to represent:

- Phi_i: the current problem instance or formal representation.
- W_i: available work resources or computational budget.
- M_i: the selected method or current candidate methods.
- T_i: time or accumulated computational cost.
- S_i: unresolved search space or remaining possibilities.
- K_i: accumulated knowledge, deductions, and learned constraints.
- F_i: feedback from prior actions and validation.

This is a conceptual schema. The current Python implementation stores problem identity and representation, iteration, an optional unresolved-count field, knowledge, feedback, and terminal status. It does not yet model every conceptual component as a first-class field.

A useful implementation-level state can be written:

X_i = (p_i, r_i, i, mu_i, K_i, F_i, t_i, o_i),

where p_i is problem identity, r_i is representation, i is iteration, mu_i is an optional exact unresolved count, t_i is terminal status, and o_i is the Boolean outcome when terminal.

### 3.3 Candidate actions

Let A(X_i) be the candidate actions available in state X_i. An action a maps a state to a proposed next state:

a: X_i -> X_(i+1)^candidate.

Examples in a SAT-oriented system could include unit propagation, pure-literal elimination, branching, clause learning, resolution, decomposition, or invoking a specialized subsolver. These are examples of possible actions, not a claim that all such actions are implemented in this repository.

Each action may carry:
- a description of the transformation;
- an estimated information gain;
- an estimated computational cost;
- a validator or proof obligation appropriate to its domain.

The action generator is itself part of the algorithm. If generating a useful action set is expensive, that expense must be included in the total runtime.

## 4. Search-space reduction and information gain

### 4.1 Exact unresolved-space count

If the unresolved set at step i is R_i, define:

mu_i = |R_i|.

For a genuine reduction:

Delta mu_i = mu_i - mu_(i+1),
rho_i = (mu_i - mu_(i+1)) / mu_i,

where mu_i > 0. Here Delta mu_i is the absolute reduction and rho_i is the fractional reduction.

If both counts are positive and the next unresolved set is no larger, the logarithmic information reduction is:

I_i = log_2(mu_i / mu_(i+1)).

For example, reducing a precisely defined unresolved set from 8 possibilities to 4 yields one bit of reduction: log_2(8/4) = 1.

The example illustrates the metric only. It does not imply that an algorithm can cheaply enumerate or count the possibilities.

### 4.2 Important edge cases

- If mu_(i+1) = mu_i, the measured reduction is zero.
- If mu_(i+1) = 0, the logarithmic expression is undefined as a finite real number. Treat exhaustion or a proven terminal result as a separate terminal event; do not silently substitute an arbitrary finite score.
- If mu_(i+1) > mu_i, the transition is not a reduction under this measure. It may still be a useful representation change, but it must not be described as monotonic search-space reduction.
- If the exact count is unknown, use an explicitly labelled estimate. Never present an estimate as an exact cardinality.
- Counting the unresolved possibilities may itself be computationally difficult. An algorithm cannot claim an efficiency improvement by using an exact count without charging the cost of obtaining that count.

The number of syntactically remaining assignments is not always the same as the number of semantically distinct possibilities. A rigorous definition of R_i must specify what counts as a distinct unresolved candidate.

### 4.3 Estimated efficiency

For an action a, define estimated efficiency:

eta_hat(a | X_i) = I_hat(a | X_i) / C_hat(a | X_i), with C_hat > 0.

The hats indicate estimates. They may be learned from previous runs, profiled measurements, domain heuristics, or analytical bounds. Their reliability must be evaluated empirically or proved.

This score is a ranking heuristic. A high estimated information gain per unit cost does not imply that the action is logically sound, that its estimate is accurate, or that it leads to a globally optimal solution.

## 5. Probabilistic action selection

A softmax policy can convert action scores into selection probabilities:

P(a | X_i) = exp(eta_hat(a | X_i) / tau) /
             sum over b in A(X_i) exp(eta_hat(b | X_i) / tau), tau > 0.

The temperature tau controls exploration:
- lower temperature concentrates probability on actions with higher scores;
- higher temperature makes the distribution more uniform;
- if all scores are equal, all actions receive equal probability.

A stable implementation subtracts the maximum logit before exponentiation to reduce numerical overflow. The repository's implementation also falls back to uniform probabilities when all estimated efficiencies are zero.

Probability is a selection policy, not a correctness mechanism. A random choice can select a poor action; repeated choices can waste time; and a probabilistic policy does not automatically establish a deterministic polynomial-time bound. Any randomized guarantee must state whether it concerns expected runtime, a high-probability runtime bound, one-sided error, or two-sided error.

## 6. Correctness, validation, and answer preservation

### 6.1 The invariant

The central safety condition for a transformation is that it preserves the answer to the original decision problem:

I_i has a solution iff I_(i+1) has a solution.

For a decision problem, the transformation must preserve YES and NO, not merely make the representation smaller or easier to search.

A validator should independently check the transformation's applicable proof obligations. The selection score must never override a failed validation result.

### 6.2 Two distinct checks

The framework separates:
- **Validity:** the proposed next state is well-formed and the action obeys its specified rules.
- **Answer preservation:** the transformation does not change the truth value of the original decision instance.

Both must pass before the transition is accepted.

A generic Boolean callback that always returns true is not a proof checker. A production validator must be specific to the problem domain and independently checkable. The current API makes the validator an injected dependency; therefore, the strength of the guarantee depends on the validator supplied by the application.

### 6.3 SAT witnesses and UNSAT proofs

For SAT:
- A YES result should include a satisfying assignment.
- A verifier evaluates the original formula under that assignment and confirms that every clause is true.

For UNSAT:
- A NO result requires a sound derivation or certificate in a proof system whose checker is implemented and trusted.
- A solver's failure to find an assignment is not sufficient.
- A timeout or resource limit means UNKNOWN, not UNSAT.

This distinction is essential. A terminal Boolean outcome is useful only when the application has a sound basis for asserting it. The core state model records True or False as terminal outcomes, but the domain layer must attach and validate the relevant witness or proof. A future extension should represent UNKNOWN/resource exhaustion separately from both Boolean answers.

### 6.4 Transition guardrails

The current engine checks that:
- the input state is not already terminal;
- an action returns a WorkState;
- problem identity is unchanged;
- the iteration increases by exactly one;
- the validator returns a ValidationResult;
- both validity and answer preservation are accepted;
- when both exact unresolved counts are available, the next count does not increase.

These are useful structural guardrails. They do not replace a mathematical proof that the validator itself is sound or that the action is complete.

## 7. Feedback, learning, and consensus

### 7.1 Feedback loop

After an accepted transition, the framework can record:
- which action was selected;
- the observed result;
- validation messages;
- measured cost and reduction;
- whether the estimates matched observed performance.

This feedback can improve future action ranking. Any learning mechanism must avoid treating an unverified result as ground truth. Historical success rates are evidence about performance, not a substitute for logical verification.

### 7.2 Consensus

For independent reported rates r_1,...,r_m, a simple summary can use the median and spread:

r_median = median(r_1,...,r_m),
spread = max_j r_j - min_j r_j.

Agreement within a chosen tolerance may indicate that measurements are consistent. It does not establish that the measurements are correct, that the underlying reasoning is sound, or that a proposed theorem is true.

Consensus is especially vulnerable when participants share the same flawed assumptions, code, data, or validator. Independent implementations and proof checking are stronger than mere agreement.

## 8. A precise research formulation

The broad intuition of ILC needs to be separated into testable claims. A possible formal research target is:

**Answer-preserving adaptive reduction hypothesis.** For a specified problem family F, there exists an effectively computable action-generation and selection procedure such that, for every input x in F, each accepted transition preserves the answer, and the procedure reaches a correctly certified terminal decision within a stated resource bound.

This statement is intentionally parameterized by a problem family, action language, validator, and resource bound. Without those definitions it is not yet a theorem.

For SAT, the strongest complexity target would be a deterministic algorithm A and constants c,k such that for every CNF formula F of length n:
1. A(F) returns SAT exactly when F is satisfiable;
2. if SAT, it supplies a satisfying assignment that can be checked in polynomial time;
3. if UNSAT, it supplies a proof or certificate checked by a sound polynomial-time verifier;
4. the total runtime, including action generation, scoring, transformations, validation, proof production, and coordination, is at most c n^k.

If such an algorithm decides arbitrary SAT in deterministic polynomial time, then SAT is in P and, because SAT is NP-complete, P = NP. This is a consequence of the target, not evidence that the target is achievable.

A weaker experimental claim might instead be that adaptive selection improves median runtime or node count on a specified benchmark distribution. That is a useful empirical result, but it is not a worst-case complexity theorem.

## 9. Complexity accounting: where hidden costs appear

The total cost must include every part of the control loop. A useful decomposition is:

T(n) = T_generate(n) + T_score(n) + T_select(n)
     + T_transform(n) + T_validate(n) + T_coordinate(n)
     + T_proof(n).

The exact terms depend on the implementation. If an action is generated by expensive search, if its score requires solving a hard subproblem, or if validation reconstructs an exponentially large object, the total procedure may still be exponential.

Important pitfalls:
- **Search-space reduction is not runtime reduction.** A compact representation may still encode exponentially many possibilities.
- **Information gain is not free.** Exact counts and high-quality estimates can be expensive to compute.
- **A polynomial number of iterations is not enough.** Each iteration must also have polynomial cost, and the number of iterations must be polynomially bounded.
- **Parallel speedup is not a worst-case proof.** Resource usage, communication, synchronization, and the number of processors must be specified.
- **Average-case performance is not worst-case complexity.** Benchmark distributions must be explicit.
- **A validator can dominate runtime.** Soundness and cost both matter.
- **Proof length matters.** If an UNSAT certificate is exponentially long, producing or checking it may defeat a polynomial total-time claim.

## 10. Relationship to SAT algorithms and proof systems

The adaptive framework can be studied against established SAT techniques. Examples include:

- **DPLL:** branching search with unit propagation and backtracking.
- **CDCL:** conflict-driven clause learning, typically with non-chronological backtracking and restart policies.
- **Unit propagation:** repeatedly assign a literal when a clause has only one unassigned literal and no satisfied literal.
- **Pure-literal elimination:** assign a variable when it occurs with only one polarity, under the standard SAT-preserving simplification.
- **Resolution:** derive consequences from clauses; resolution proofs provide a well-studied route for certifying UNSAT.
- **XOR reasoning:** exploit parity constraints when formulas contain or can be translated into XOR structure.
- **Structural decomposition:** use graph structure, variable interactions, or problem-specific structure to split work.

These techniques can be represented as candidate actions only after their preconditions and preservation properties are specified. Some are simplifications, some are branching decisions, and some extend the proof state. They should not all be scored or validated as if they were identical transformations.

A fair experiment should compare the adaptive policy against:
1. a fixed deterministic action order;
2. a conventional DPLL/CDCL baseline;
3. random action selection;
4. a greedy highest-score policy;
5. ablations with feedback, consensus, or selected heuristics disabled.

Use identical instance sets, resource limits, hardware, solver settings, and correctness checks.

## 11. Experimental program

A disciplined research program can proceed in stages.

### Stage A — Definitions and invariants
- Define the problem family and input encoding.
- Define the unresolved set R_i precisely.
- Specify what each action is allowed to change.
- State and prove each action's answer-preservation condition.
- Separate SAT, UNSAT, and UNKNOWN terminal outcomes.

### Stage B — SAT baseline engine (initial implementation complete)
- CNF representation and DIMACS parser are implemented.
- DPLL with unit propagation and four fixed branching heuristics is implemented.
- SAT assignments are checked against the original formula.
- UNSAT results include exhaustive DPLL decision trees checked by a separate propagation routine.
- A node budget returns UNKNOWN rather than UNSAT.
- Node, decision, propagation, and conflict counters are recorded. Benchmark timing and policy-choice reporting are available.

### Stage C — Adaptive policy (first experimental implementation complete)
- Candidate branching heuristics are generated from each residual CNF state.
- Heuristic scores estimate splitting usefulness and are treated as estimates, not exact information gain.
- The IndefiniteLaw softmax policy selects a branch-variable heuristic at each search node.
- DPLL still explores both truth values, so policy choice changes ordering without removing branches.
- Predicted-versus-observed calibration and greedy-policy ablations remain future work.

### Stage D — Adversarial evaluation
- Include random formulas and structured families such as pigeonhole formulas.
- Include satisfiable and unsatisfiable instances.
- Vary variable count, clause count, clause width, density, and structure.
- Include cases where heuristics are known to behave poorly.
- Use held-out instances to reduce overfitting to benchmark patterns.

### Stage E — Complexity and proof work
- Derive upper bounds for action generation, selection, transition, and validation.
- Prove termination and completeness for the specified problem family.
- Establish the growth of the number of steps.
- Distinguish empirical trends from asymptotic theorems.
- Attempt to prove the polynomial bound; if it fails, identify the obstruction rather than hiding it in an estimate.

## 12. What would count as evidence?

| Evidence | What it supports | What it does not establish |
|---|---|---|
| Unit tests | Local implementation behavior | General mathematical correctness |
| SAT witness checking | Correctness of a particular SAT witness | Correctness of all solver outputs |
| Checked UNSAT proof | Correctness of a particular UNSAT derivation, assuming a sound checker | Polynomial-time solving for all formulas |
| Benchmark improvement | Better performance on the measured benchmark | Worst-case polynomial runtime |
| Polynomial bound for a restricted family | A result for that defined family | A result for arbitrary SAT |
| Sound, complete polynomial-time SAT algorithm | SAT is in P; therefore P = NP | No additional inference is needed for the equality |

A proof of a universal claim must cover every input in its stated domain, not merely many examples.

## 13. Current repository implementation

The current codebase provides:
- immutable WorkState records with recursively frozen built-in container representations;
- candidate Action objects with estimated gain and cost;
- numerically stable information-gain calculation, including near-equal and very large exact counts;
- standard softmax action probabilities with temperature-preserving scaling;
- injected validation requiring both valid and answer_preserving;
- state identity and iteration checks, plus preservation of prior knowledge and feedback;
- median/spread consensus reporting;
- a CNF data model and strict DIMACS parser;
- DPLL with unit propagation and first, maximum-occurrence, shortest-clause, and balanced-occurrence branching rules;
- SAT witness verification against the original CNF;
- exhaustive DPLL UNSAT refutation trees and a separate proof-checking propagation routine;
- an UNKNOWN outcome when a configured node budget is exhausted;
- an adaptive solver that uses the IndefiniteLaw softmax policy to select a branch heuristic per node;
- a benchmark runner comparing fixed DPLL with adaptive selection.

The current codebase does **not** yet provide:
- an industrial-grade SAT solver; the experimental CDCL engine is not production-hardened;
- full DRAT/LRAT or resolution proof production; the current proof format is deletion-free RUP/DRUP;
- a large standard benchmark corpus or differential verification against independent solvers;
- a universal action generator for arbitrary computational problems;
- a proof of a polynomial worst-case bound for arbitrary SAT;
- a theorem establishing P = NP or P != NP.

The example validator in the README remains deliberately illustrative. It returns an accepted result to demonstrate the generic API; it must not be used as evidence of correctness. The SAT engine uses domain-specific checks instead.

## 14. Open questions

1. What exact mathematical object does the operator * denote: a single function, a policy over actions, a family of transformations, or a meta-algorithm?
2. How is the candidate-action set generated, and can that generation be bounded polynomially?
3. What is the precise semantic definition of the unresolved search space?
4. Can useful information gain be estimated without solving an equally hard problem?
5. Which invariants guarantee that every accepted transformation preserves the original answer?
6. How can the current DPLL refutation certificates be cross-checked and extended to standard formats such as DRAT/LRAT?
7. Can the policy guarantee progress, or can it cycle among equivalent states?
8. What assumptions make the method complete?
9. Is the claimed bound deterministic, expected, high-probability, average-case, or restricted to a special input family?
10. Can all costs—including proof production and validation—be bounded polynomially?

## 15. Conclusion

The strongest defensible interpretation of the Indefinite Law Conjecture at this stage is an **adaptive, probabilistic, validation-gated framework for selecting and applying problem transformations**.

Its promising research idea is the feedback-driven coordination of methods: choose actions based on estimated usefulness, validate them rigorously, learn from outcomes, and preserve the original problem's truth value. Its central mathematical challenge is proving that this process is not merely a heuristic search strategy, but a sound, complete, and resource-bounded algorithm for a clearly specified problem class.

For the P-versus-NP connection, the facts are:

P subseteq NP; SAT belongs to NP; SAT is NP-complete.

Whether P = NP remains unresolved. The ILC becomes relevant to that question only if it yields a fully specified, sound, complete, deterministic polynomial-time algorithm for arbitrary SAT (or another NP-complete problem). Until such a proof exists, the conjecture should be treated as an open research program—not as a solution to P versus NP.

---

## Further reading

- Stephen Cook, “The Complexity of Theorem-Proving Procedures” (1971), introducing the foundational NP-completeness result.
- Richard Karp, “Reducibility Among Combinatorial Problems” (1972), foundational work on NP-completeness.
- Standard texts on computational complexity, SAT solving, DPLL/CDCL, and proof complexity should be used to formalize and benchmark the proposed framework.


## 16. CDCL extension and proof checking

The repository now includes an experimental CDCL backend in the Python module indefinite_law.cdcl. It implements scan-based unit propagation, decision levels, an implication trail, first-UIP conflict analysis, learned asserting clauses, non-chronological backjumping, and optional geometric restarts. The solver retains learned clauses across restarts. Its branch heuristic is deterministic maximum occurrence over unresolved original clauses; it is not yet an adaptive IndefiniteLaw branch policy.

For UNSAT, the backend emits a deletion-free sequence of learned clauses. Each addition is checked by reverse unit propagation (RUP) against the original CNF plus prior additions; the final clause must be empty. This is a DRUP-style RUP trace, not a full DRAT/LRAT implementation. The checker rejects non-RUP steps, tautological additions, malformed literals, and traces without a final empty clause. External proof-checker validation is still needed for stronger independent assurance.

The CDCL solver supports a decision budget and returns UNKNOWN when it is exhausted. Optional restarts use a geometrically increasing conflict interval. The implementation uses full-clause scans, not watched literals, and omits VSIDS, clause deletion, preprocessing, XOR reasoning, and parallel search. Learned-clause and proof costs must be included in performance analysis. CDCL completeness does not imply polynomial worst-case runtime.

A numerical edge case in information_gain_bits was also fixed: near-equal huge integer counts now use high-precision decimal arithmetic before the final float conversion, preserving representable subnormal information gains that ordinary float division would underflow to zero.


## 17. CDCL scalability and proof interoperability

The current experimental CDCL implementation now uses two watched literals per non-unit clause. Propagation visits clauses watching the literal just falsified, attempts to move that watch to a non-false literal, and otherwise reports a conflict or enqueues the remaining watched literal. This replaces repeated full-formula scans during propagation.

Branch selection uses VSIDS-style variable activity: variables participating in conflict analysis are bumped, the increment is decayed geometrically, and saved phases are reused after backtracking. This is a compact educational implementation of the activity principle, not a byte-for-byte reproduction of MiniSat or Glucose.

Optional learned-clause reduction runs after a configured number of learned clauses. It preserves original clauses and all currently locked reason clauses, ranks eligible learned clauses by LBD and width, and removes weaker candidates from the search database. Deleted clauses remain in the proof trace: proof production and search-database retention are separate concerns.

The solver exports deletion-free RUP traces as DRUP text (zero-terminated clauses, ending with an empty clause). The package can run an installed `drat-trim` executable against the original DIMACS input and exported proof. External checking is optional and explicitly reports unavailable, timeout, pass, or failure; a missing executable is never treated as a successful check. The in-process RUP verifier remains the always-on check.

The benchmark runner now compares fixed DPLL, adaptive DPLL, and watched-literal CDCL. It exposes restart and learned-clause reduction intervals, can save DRUP files, and can invoke an external checker. Benchmark timing and proof sizes remain empirical evidence only. The solver still lacks watched-literal optimizations found in production solvers, VSIDS rescaling sophistication, clause minimization, preprocessing, XOR reasoning, parallel search, and full DRAT/LRAT support. No polynomial worst-case bound is claimed.


## 18. Independent solver checks and benchmark corpus

The optional `verification` extra installs python-sat (PySAT). The test suite uses PySAT's Glucose3 solver as an independent decision oracle on a seeded set of small CNF formulas. Each local CDCL SAT witness is checked against the original CNF; each local UNSAT result must also pass the repository's RUP proof verifier. Agreement with Glucose3 is differential evidence for the tested instances, not a proof of the implementation for all formulas.

A manifest-driven corpus runner is available at `benchmarks/run_corpus.py`. It accepts local DIMACS files listed in a versioned JSON manifest, records each input's SHA-256 hash and provenance fields, compares the local solver with PySAT Glucose3, and verifies certificates. It treats UNKNOWN as unresolved rather than a disagreement and exits unsuccessfully if a decided result disagrees with the reference or its certificate fails.

The repository includes only tiny SAT/UNSAT fixtures for CI. It does not bundle a SAT Competition archive. Researchers should obtain a licensed archive from the official SAT Competition site, record track/year/instance IDs in the manifest, retain exact input hashes, and publish solver versions, hardware, limits, and results. No benchmark corpus result establishes a worst-case complexity bound.


## Formal proof obligations and finite Scheme harness

The formal requirements for treating ILC as a derivation calculus are consolidated in docs/FORMAL_PROOF_OBLIGATIONS.md. Soundness, completeness, polynomial proof length, and polynomial-time verification provide an NP-style certificate system; they do not give a polynomial-time proof search algorithm. A polynomially verifiable dual certificate system for complements has the distinct consequence NP = coNP, with the corresponding polynomial-hierarchy collapse. Rule side conditions, candidate generation, arithmetic bit complexity, and proof construction must all be charged to the verifier or search algorithm.

The R7RS Scheme harness in scheme/test-harness.scm exercises finite verifier and reduction examples. Its fuel counter is cooperative, not a process sandbox: verifier functions must explicitly call consume!, and an operating-system timeout is needed for untrusted or non-cooperative code. The harness tests finite instances only and proves no asymptotic bound, hardness result, or P-versus-NP separation. See scheme/README.md for execution instructions.
