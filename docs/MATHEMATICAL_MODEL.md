# Mathematical model and research boundaries

## State

The conceptual state is
\[
X_i=(\Phi_i,W_i,M_i,T_i,S_i,K_i,F_i).
\]
The core implementation stores problem identity and representation, iteration,
an optional exact unresolved count, knowledge, feedback, and terminal status.
Workforce, method, time, and scope can be supplied by higher-level orchestration.

## Efficiency

For a candidate transformation a, estimate information gain per cost:
\[
\widehat\eta(a\mid X)=
\frac{\widehat I(a\mid X)}{\widehat C(a\mid X)},\qquad
\widehat I=\log_2\frac{\widehat\mu(X)}{\widehat\mu(X_a)}.
\]
The hats are essential: estimates guide ranking, not correctness. Exact search-space
counts are optional because computing them may itself be intractable.

## Probability policy

The implementation uses a softmax policy:
\[
P(a\mid X)=
\frac{\exp(\widehat\eta(a\mid X)/\tau)}
{\sum_{b\in\mathcal A(X)}\exp(\widehat\eta(b\mid X)/\tau)},\quad \tau>0.
\]
This is an exploration heuristic, not a law guaranteeing correctness or polynomial
expected runtime. If every estimated gain is zero, selection falls back to uniform.

## Validation, consensus, and feedback

An application supplies a problem-specific validator. A transition is accepted only
when both validity and answer preservation are reported. Consensus summarizes
independent rate reports but is not a proof or correctness checker. The engine also
checks problem identity, iteration progression, and monotonicity when exact unresolved
counts are supplied.

## Terminal values

A terminal state records a Boolean decision. Both True and False are legitimate
outcomes (for example SAT and UNSAT); neither is intrinsically assigned a higher value.
Applications should attach a witness for positive answers and an appropriate sound
certificate or proof for negative answers.

## Complexity boundary

The conjectural target is:
\[
\forall x\in NP,\quad \text{the procedure returns the correct decision in polynomial cost}.
\]
No such guarantee follows from adaptive selection, parallelism, consensus, calculus-
inspired rate metrics, or information-gain scoring alone. Discovery, scoring, validation,
and coordination all count toward runtime. This repository is an experimental framework;
it does not claim to solve arbitrary SAT in polynomial time or prove P = NP.
