# INDEFINITE-LAW-CONJECTURE

**An adaptive, probabilistic, validated problem-solving framework and experimental research platform.**

The Indefinite-Law-Conjecture (ILC) project studies an adaptive operator, written `*`, as a state-transition system. It explores structural discovery, adaptive method selection, estimated information gain per computational cost, probabilistic action selection, validation gates, feedback, and rate consensus.

The project combines practical SAT-solving experiments with a separate mathematical research programme concerning proof systems, reductions, computational resource accounting, and the P-versus-NP problem.

> [!IMPORTANT]
> **Research boundary:** This repository does not claim a polynomial-time algorithm for arbitrary SAT, a proof that P = NP, or a universal solver. The probability policy is heuristic. Every complexity claim must account for method discovery, scoring, validation, coordination, proof production, and all other computational work.

---

## Contents

- [Project scope](#project-scope)
- [Current implementation](#current-implementation)
- [Installation and tests](#installation-and-tests)
- [Minimal example](#minimal-example)
- [SAT experimental engine](#sat-experimental-engine)
- [QAOA experiments](#qaoa-experiments)
- [Human–Matrix Atlas](#humanmatrix-atlas)
- [Future-aware vision experiment](#future-aware-vision-experiment)
- [ILC mathematical framework](#ilc-mathematical-framework)
- [P versus NP: formal foundations](#p-versus-np-formal-foundations)
- [Proof systems and ILC hypotheses](#proof-systems-and-ilc-hypotheses)
- [Karp reductions and resource accounting](#karp-reductions-and-resource-accounting)
- [Classical complexity barriers](#classical-complexity-barriers)
- [Barrier-aware research directions](#barrier-aware-research-directions)
- [Documentation](#documentation)
- [Aura extension formats](#aura-extension-formats)
- [Roadmap](#roadmap)
- [Scientific and implementation limitations](#scientific-and-implementation-limitations)
- [License](#license)

## Project scope

The project has four related but distinct concerns:

1. **Adaptive problem solving:** select and apply transformations using heuristic estimates of information gain and computational cost.
2. **Validated computation:** require problem-specific checks of correctness and answer preservation; produce checkable SAT evidence.
3. **Experimental evaluation:** compare solver policies and backends on reproducible, provenance-tracked instances.
4. **Complexity-theoretic research:** formalize proof-system and constructive-search hypotheses while accounting for known barriers.

Experimental performance is evidence about the tested workloads and implementations. It is not, by itself, an asymptotic complexity theorem.

## Current implementation

The repository currently documents the following implementation areas:

- Immutable problem states with optional exact unresolved-space counts.
- Candidate transformations with estimated information gain and computational cost.
- Information-gain calculation:
  \[
  IG=\log_2\left(\frac{N_{\mathrm{before}}}{N_{\mathrm{after}}}\right).
  \]
- Softmax action selection over estimated gain-per-cost.
- Mandatory problem-specific validation of correctness and answer preservation.
- Guardrails for problem identity, iteration progression, and non-increasing exact unresolved counts.
- Median-based rate-consensus reporting; agreement is not proof.
- A CNF model and DIMACS parser.
- DPLL with unit propagation and four branching heuristics.
- SAT assignments checked against the original formula.
- UNSAT results accompanied by independently checked exhaustive DPLL refutation trees.
- A node budget that returns `UNKNOWN` rather than an unsupported `UNSAT` result.
- An adaptive SAT solver that uses the IndefiniteLaw softmax policy to select branch heuristics while still exploring both truth values.
- A watched-literal CDCL backend with first-UIP conflict analysis, VSIDS-style activity, phase saving, non-chronological backjumping, and optional geometric restarts.
- Learned-clause database reduction that protects active reason clauses and retains a complete RUP proof trace.
- Deletion-free RUP proof traces for CDCL UNSAT results, strict DRUP text export, and an optional external `drat-trim` verification hook.
- A benchmark runner comparing fixed DPLL, adaptive DPLL, and watched-literal CDCL, including proof-size metrics.
- A manifest-driven SAT Competition corpus runner with independent PySAT/Glucose3 differential checks and per-instance SHA-256 provenance.
- Human–Matrix Atlas signal-model sandbox with validated normalized inputs and tests.
- An explicit six-qubit, depth-\(p=2\) Ising QAOA model with six Z coefficients and all fifteen ZZ couplings.

The list above describes the project scope. Consult the implementation and tests to establish the exact status of any individual feature in a particular revision.

## Installation and tests

Install the development and optional science/realtime dependencies:

```bash
python -m pip install -e '.[dev,science,realtime]'
pytest
```

Optional QAOA simulator dependencies:

```bash
python -m pip install -e '.[dev,quantum]'
python examples/qaoa_path_selection.py
```

Run the original six-qubit ILC QAOA model:

```bash
python -m pip install -e '.[quantum]'
python examples/indefinite_law_qaoa_model.py
```

## Minimal example

```python
from indefinite_law import Action, IndefiniteLaw, ValidationResult, WorkState


def validate(before, after, action):
    # Demonstration only: replace with an independent,
    # problem-specific correctness and preservation checker.
    return ValidationResult(
        valid=True,
        answer_preserving=True,
        message="demo checker",
    )


state = WorkState(
    problem="example",
    representation={"remaining": 8},
    unresolved_count=8,
)

action = Action(
    name="demonstration-reduction",
    apply=lambda current: WorkState(
        problem=current.problem,
        representation={"remaining": 4},
        iteration=current.iteration + 1,
        unresolved_count=4,
    ),
    estimated_information_gain=1.0,
    estimated_cost=1.0,
)

record = IndefiniteLaw(validate).step(state, [action])
print(record.after)
```

The example validator is illustrative. A validator that blindly returns `valid=True` provides no mathematical guarantee. A production validator must independently verify the transformation and its answer-preservation obligation.

## SAT experimental engine

The SAT engine provides a concrete environment for evaluating adaptive search strategies.

### Evidence semantics

- A `SAT` result must include an assignment checked against the original CNF formula.
- An `UNSAT` result must include a refutation artifact accepted by an independent checker.
- A budget-exhausted run must return `UNKNOWN` (or an equivalent indeterminate status), not `UNSAT`.
- Solver agreement is useful differential evidence, but independent implementations can still share assumptions or bugs.
- Benchmark results should retain instance identity, solver configuration, random seed, resource limits, and provenance.

### Solver families

The documented experiments include:

- Fixed-heuristic DPLL.
- Adaptive DPLL using the ILC selection policy.
- Watched-literal CDCL with conflict analysis and learned clauses.

The adaptive policy selects a branching heuristic; it does not eliminate the need to explore both truth values. A heuristic score is not a correctness proof and does not, by itself, provide a worst-case runtime bound.

## QAOA experiments

The repository includes two distinct QAOA experiments:

1. A graph-derived path-cost example.
2. The original six-qubit, \(p=2\) Ising model with six Z coefficients and all fifteen ZZ couplings.

The original model is implemented in `src/indefinite_law/qaoa_model.py`, with an example at `examples/indefinite_law_qaoa_model.py` and regression tests in `tests/test_qaoa_model.py`.

The implementation uses exact statevector simulation and classical COBYLA angle optimization. This is not evidence of quantum advantage. The model specification documents logical-qubit mapping, Hamiltonian construction, circuit layout, measurement bit-order convention, and simulation limitations.

## Human–Matrix Atlas

The Atlas is a domain-specific research sandbox for normalized biological and environmental signal proxies. It is intentionally separate from claims about consciousness or fundamental physics.

- [Interactive 3D Atlas and signal explorer](web/human-matrix/)
- [Human–Matrix Atlas research document](docs/HUMAN_MATRIX_ATLAS.md)
- [Matrix-Decoder Technology Standard draft 0.1](docs/MATRIX_DECODER_STANDARD.md)
- [Matrix Physics — Chapter 1](docs/MATRIX_PHYSICS_CHAPTER_1.md)
- [Synthetic example record](examples/human_matrix_demo.json)

Python API: `MatrixInputs`, `MatrixResult`, and `evaluate_matrix` from `indefinite_law`.

The demo accepts values in \([0,1]\) and computes transparent weighted indices. Coefficients are illustrative and not empirically calibrated. The software does not measure consciousness, diagnose health, estimate biological age, or demonstrate consciousness transfer, quantum advantage, or interdimensional travel. The website uses Three.js from a CDN.

## Future-aware vision experiment

Run the dependency-light timeline and empirical forecast demo:

```bash
python examples/future_vision_demo.py
```

See [Future-Aware Quantum Vision](docs/FUTURE_AWARE_QUANTUM_VISION.md) for the YOLO adapter, event schema, replay semantics, Qiskit confidence encoding, teleportation-circuit construction, MQTT publishing, and scientific limitations.

See [Teleportation Notes](docs/QUANTUM_TELEPORTATION_NOTES.md) for the quantum protocol boundary.

---

## ILC mathematical framework

### Operator semantics

The symbol `*` denotes an adaptive state-transition operator, not ordinary multiplication:

\[
X_{t+1}=*(X_t;\theta_t),
\]

where \(\theta_t\) represents the current policy, resource limits, candidate methods, and validation configuration.

A useful abstract execution tuple is:

\[
*=(W,M,T,S,F,R_c),
\]

where:

- \(W\): workforce or computational agents;
- \(M\): selected method;
- \(T\): time or computational budget;
- \(S\): search scope;
- \(F\): transformation or algorithm;
- \(R_c\): computational resources.

A candidate action may be scored using estimated information gain per cost:

\[
u(a\mid X_t)=
\frac{\widehat{IG}(a\mid X_t)}
     {\widehat C(a\mid X_t)+\varepsilon}.
\]

A softmax policy can select among candidates:

\[
\Pr(a_i\mid X_t)=
\frac{\exp(u(a_i\mid X_t)/\tau)}
     {\sum_j\exp(u(a_j\mid X_t)/\tau)},
\]

where \(\tau>0\) is a temperature parameter. This is a heuristic policy. It does not imply that the estimates are calibrated, that the selected action is optimal, or that the overall algorithm is polynomial-time.

### Validation gate

For a transformation \(a:X\mapsto X'\), the validator must establish the relevant problem-specific obligations. For decision-preserving transformations, the central obligation is:

\[
x\in L\iff \Phi(x)\in L'.
\]

A state transition should be accepted only when its identity, representation, iteration, and problem-specific invariants are checked. An exact unresolved-space count may be used as a guardrail when its meaning and computation are themselves exact and justified.

### Full computational accounting

Any complexity analysis must charge for the complete pipeline:

\[
T_{\mathrm{total}}=
T_{\mathrm{discover}}+
T_{\mathrm{score}}+
T_{\mathrm{select}}+
T_{\mathrm{transform}}+
T_{\mathrm{validate}}+
T_{\mathrm{coordinate}}+
T_{\mathrm{proof}}.
\]

This is an accounting template, not a claim that each term is independent. The implementation must avoid double-counting shared work and must include memory, communication, preprocessing, and certificate production where relevant.

---

## P versus NP: formal foundations

Let \(\Sigma=\{0,1\}\), and let \(L\subseteq\Sigma^*\) be a language.

\[
P=\bigcup_{k\geq 1} DTIME(n^k).
\]

The verifier characterization of NP is:

\[
L\in NP
\iff
\exists V\in P,\ \exists k\geq 1:
\quad
x\in L
\iff
\exists w,\ |w|\leq (|x|+1)^k,\ V(x,w)=1.
\]

The co-NP class is:

\[
coNP=\{L\subseteq\Sigma^*:\overline L\in NP\}.
\]

Equivalently, membership in a co-NP language has a polynomially bounded universally quantified verifier characterization.

The standard inclusions are:

\[
P\subseteq NP\cap coNP
\subseteq NP\cup coNP
\subseteq PH
\subseteq PSPACE
\subseteq EXP.
\]

The central open question is:

\[
\boxed{P\stackrel{?}{=}NP}.
\]

Polynomial-time verification of a certificate does not imply polynomial-time discovery of that certificate:

\[
\operatorname{Verify}\in P
\not\Rightarrow
\operatorname{Search}\in P.
\]

This distinction is fundamental to the ILC research programme.

## Proof systems and ILC hypotheses

Let \(\mathcal D_L\) be a proof system for a language \(L\), with verifier:

\[
Verify_{\mathcal D_L}(x,\pi)\in\{0,1\}.
\]

### Membership proof obligations

**Soundness**

\[
\forall x,\pi:\quad
Verify_{\mathcal D_L}(x,\pi)=1
\implies x\in L.
\]

**Completeness**

\[
\forall x\in L,\quad
\exists\pi:\ Verify_{\mathcal D_L}(x,\pi)=1.
\]

**Polynomial proof size and verification**

There must be polynomials \(p,q\) such that:

\[
\forall x\in L,\quad
\exists\pi:
\begin{cases}
Verify_{\mathcal D_L}(x,\pi)=1,\\
|\pi|\leq p(|x|),\\
T_{Verify}(x,\pi)\leq q(|x|+|\pi|).
\end{cases}
\]

The runtime bound is written in terms of the actual encoded input and proof lengths. If \(|\pi|\) is polynomial in \(|x|\), this gives polynomial verification in \(|x|\).

### ILC-H1 — Polynomially bounded membership proofs

For every \(L\in NP\), there is a sound, complete proof system with polynomially bounded proofs and polynomial-time verification.

This is an NP-style certificate-system condition. It does **not** establish \(P=NP\): it does not guarantee that a proof can be found in polynomial time.

### ILC-H2 — Polynomially bounded refutations

A refutation system for \(L\) certifies \(x\notin L\).

For a single language, polynomially bounded membership and refutation certificates establish:

\[
L\in NP\cap coNP.
\]

They do not, by themselves, establish \(NP=coNP\).

The class-wide condition is:

\[
\boxed{\forall L\in NP,\quad \overline L\in NP.}
\]

It is sufficient to establish this condition for an NP-complete language under polynomial-time many-one reductions. Under this class-wide condition:

\[
NP=coNP\implies PH=NP.
\]

### ILC-H3 — Constructive polynomial-time decision

The decisive constructive condition can be stated for an NP-complete language \(L_c\):

There is a deterministic polynomial-time algorithm \(S\) that, for every \(x\in L_c\), constructs a polynomial-size accepting derivation \(\pi=S(x)\), and the derivation verifier is sound and polynomial-time.

The decision algorithm is:

\[
A(x)=
\begin{cases}
1,&Verify_{\mathcal D_{L_c}}(x,S(x))=1,\\
0,&\text{otherwise}.
\end{cases}
\]

For \(x\in L_c\), completeness of the constructive procedure gives acceptance. For \(x\notin L_c\), soundness prevents acceptance. Thus \(A\) decides \(L_c\) in polynomial time.

Since \(L_c\) is NP-complete:

\[
L_c\in P\implies P=NP.
\]

An alternative is to establish a uniform polynomial-time decision procedure for every language in NP. The quantifiers and uniformity requirements must be explicit.

### ILC-H0 — No hidden computational power

For every inference rule \(r\), all side conditions and rule checks must be effectively specified and polynomial-time computable in the encoded rule instance:

\[
T_{\phi_r}(I_r)\leq poly(|I_r|).
\]

The calculus must also account for:

- Rule-schema encoding and parameter sizes.
- Intermediate derivation representations.
- Oracle queries, if any.
- Preprocessing and structural discovery.
- Proof construction and verification.
- Memory and communication costs.

A polynomial proof length is not meaningful if a rule hides an expensive computation in an unchecked side condition.

---

## Karp reductions and resource accounting

A polynomial-time many-one (Karp) reduction from \(A\) to \(B\) is a polynomial-time computable function \(f\) satisfying:

\[
\forall x,\quad x\in A\iff f(x)\in B.
\]

The standard closure property is:

\[
B\in P\land A\leq_p B\implies A\in P.
\]

A Karp reduction maps instances; witness translation is an additional property, not part of the definition. If the ILC implementation needs certificate translation, specify it separately. For example:

\[
g(x,w_A)=w_B
\]

with polynomial-time computability and:

\[
V_A(x,w_A)=1
\implies
V_B(f(x),g(x,w_A))=1.
\]

Any certificate-size bound must account for both input and witness length:

\[
|g(x,w_A)|\leq poly(|x|+|w_A|).
\]

### Fuel-bounded harnesses

A general verifier's resource budget must depend on both the input and witness:

\[
B(n,m)=c(n+m+1)^d,
\]

where \(n=|x|\) and \(m=|w|\).

A harness should enforce this budget through instrumentation or a controlled execution model. A verifier's self-reported step count is not, by itself, a hard execution limit.

If the budget is exhausted, the result is:

```text
INDETERMINATE
```

or an equivalent `UNKNOWN` status—not rejection and not evidence of hardness.

Finite-domain tests can find implementation defects and counterexamples within the tested bounds. They cannot prove a universal asymptotic polynomial bound.

---

## Classical complexity barriers

The following barriers constrain broad classes of proof techniques. They are not proofs that P versus NP is unresolvable.

| Barrier | Formal idea | Research consequence |
|---|---|---|
| Relativization | Baker–Gill–Solovay established oracles \(A,B\) such that \(P^A=NP^A\) and \(P^B\ne NP^B\). | A proof technique that relativizes cannot, by itself, settle the unrelativized P-versus-NP question. |
| Natural proofs | Razborov–Rudich identify properties that are constructive, large, and useful against a circuit class. | Under standard strong pseudorandom-function assumptions, natural proofs cannot establish the relevant strong circuit lower bounds against \(P/poly\). |
| Algebrization | Aaronson–Wigderson extend relativization analysis to oracle access and suitable low-degree algebraic extensions. | Algebrizing techniques alone cannot settle several major complexity separations, including P versus NP. |

### Relativization

The oracle statement is:

\[
\exists A,B\subseteq\{0,1\}^*:
\quad
P^A=NP^A
\quad\land\quad
P^B\ne NP^B.
\]

The ILC calculus should record whether a proposed argument relativizes. A non-relativizing argument is not automatically sufficient; it must still establish its claims without hidden assumptions.

### Natural proofs

A natural property against a circuit class \(\mathcal C\) has three central features:

1. **Constructivity:** the property can be decided in time polynomial in the truth-table size \(N=2^n\).
2. **Largeness:** a sufficiently large fraction of Boolean functions possess the property, commonly expressed as at least \(2^{-O(n)}\).
3. **Usefulness:** functions in the property are excluded from \(\mathcal C\).

The barrier is conditional on cryptographic pseudorandomness assumptions. It is not an unconditional prohibition on all combinatorial circuit lower bounds.

### Algebrization

Algebrization considers oracle computations together with suitable low-degree extensions of oracle functions over finite fields. It strengthens the relativization barrier. It does not rule out every use of algebra, arithmetization, or diagonalization; it constrains arguments that remain valid in the algebrized setting.

---

## Barrier-aware research directions

### Algorithmic lower bounds — Williams-style methods

A representative implication is:

\[
\exists\epsilon>0:
\quad
CircuitSAT_n\text{ solvable in }
O(2^{n-n^\epsilon})
\implies
NEXP\not\subseteq P/poly,
\]

under the relevant uniformity and circuit-size conditions.

The significance is methodological: sufficiently strong algorithms for restricted circuit satisfiability can imply circuit lower bounds. This is not a polynomial-time SAT algorithm and does not itself prove \(P\ne NP\).

### Proof complexity — Cook–Reckhow

The Cook–Reckhow characterization states:

\[
NP=coNP
\iff
\exists\text{ a polynomially bounded propositional proof system for }TAUT.
\]

Consequently, proving super-polynomial proof-size lower bounds for every propositional proof system would establish:

\[
NP\ne coNP\implies P\ne NP.
\]

This is a separate research route from constructive SAT solving. It concerns the shortest proofs available in arbitrary propositional proof systems, not only the proof format implemented in this repository.

---

## Documentation

- [Consolidated research documentation](documentation.md) — unified explanation of the conjecture, operator semantics, state model, information gain, probabilistic selection, validation, feedback, consensus, SAT, P versus NP, complexity accounting, hypotheses, and experiments.
- [Mathematical model](docs/MATHEMATICAL_MODEL.md) — concise formal model and research boundaries.
- [SAT experimental engine](docs/SAT_EXPERIMENTS.md) — CNF/DIMACS, DPLL, certificates, adaptive branching, and benchmarks.
- [CDCL engine](docs/CDCL_EXPERIMENTS.md) — first-UIP learning, backjumping, restarts, and RUP proofs.
- [Benchmark harness](benchmarks/README.md) — reproducible experiment instructions.
- [ILC QAOA model](docs/INDEFINITE_LAW_QAOA_MODEL.md) — model specification and simulation limitations.
- [Human–Matrix Atlas](docs/HUMAN_MATRIX_ATLAS.md) — domain-specific signal-model sandbox.
- [Future-Aware Quantum Vision](docs/FUTURE_AWARE_QUANTUM_VISION.md) — forecast and quantum-protocol experiment.
- [Quantum teleportation notes](docs/QUANTUM_TELEPORTATION_NOTES.md) — protocol boundary and limitations.

## Aura extension formats

- [Aura extension specification](docs/AURA_EXTENSION_SPEC.md) — common envelope, format versioning, security model, and runtime boundary.
- [Extension catalog](extensions/README.md) — individual format READMEs and categories.
- [Extension registry](extensions/registry.json) — machine-readable list of documented formats.
- [Example research workflow](examples/aura-research-workflow.yaml) — illustrative manifest; requires a conforming Aura host.

The catalog defines proposed file contracts. It does not claim that a general Aura extension loader is implemented.

## Roadmap

1. Differential-test SAT witnesses and UNSAT certificates against independent solver and checker implementations.
2. Expand from the current RUP subset to full DRAT/LRAT support and validate emitted proofs with external checkers.
3. Expand the manifest-driven benchmark corpus with licensed, held-out SAT Competition instances.
4. Calibrate predicted information gain and cost against observed outcomes.
5. Compare fixed, random, greedy, and adaptive policies over repeated seeds.
6. State and prove—or find counterexamples to—each claimed invariant and complexity bound.
7. Validate Atlas coefficients on documented datasets before making empirical claims.
8. Audit all derivation rules and transformations for hidden computational work.
9. Keep finite experimental results separate from universal asymptotic claims.

## Scientific and implementation limitations

- Heuristic selection is not a proof of optimality or polynomial runtime.
- Solver performance on finite benchmark sets does not establish worst-case complexity.
- SAT witnesses and UNSAT proof traces must be checked by trusted, independent validation code.
- `UNKNOWN` is a legitimate result when resource limits prevent a conclusion.
- A polynomially bounded proof system does not imply polynomial-time proof search.
- A result for one language does not imply a class-wide result unless the language is appropriately complete or the quantifiers cover the whole class.
- QAOA simulation and classical parameter optimization do not establish quantum advantage.
- Normalized Atlas indices are illustrative until calibrated and validated against suitable datasets.
- The future-aware vision and teleportation materials are experimental software/research notes, not evidence of future perception or physical quantum teleportation by the application.

## License

MIT
