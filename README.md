# INDEFINITE-LAW-CONJECTURE

**A research implementation of an adaptive, probabilistic, validated problem-solving framework.**

The project formalizes the proposed indefinite-law operator, written `*`, as a state-transition system. It explores adaptive method selection, estimated information gain per computational cost, probabilistic action selection, validation gates, feedback and rate consensus.

> **Research boundary:** this repository does not claim a polynomial-time algorithm for arbitrary SAT, a proof of P = NP, or a universal solver. The probability policy is a heuristic. Any complexity claim must include the cost of method discovery, scoring, validation and coordination.

## Current implementation

- Immutable problem states with optional exact unresolved-space counts.
- Candidate transformations with estimated information gain and computational cost.
- Information-gain calculation: `log2(before_count / after_count)`.
- Softmax action selection over estimated gain-per-cost.
- Mandatory problem-specific validation of correctness and answer preservation.
- Guardrails for problem identity, iteration progression, and non-increasing exact unresolved counts.
- Median-based rate consensus reporting (agreement is not proof).
- A CNF model and DIMACS parser.
- DPLL with unit propagation and four branching heuristics.
- SAT assignments checked against the original formula.
- UNSAT results accompanied by independently checked exhaustive DPLL refutation trees.
- A node budget that returns UNKNOWN rather than an unsupported UNSAT result.
- An adaptive SAT solver using the IndefiniteLaw softmax policy to select branch heuristics while still exploring both truth values.
- A watched-literal CDCL backend with first-UIP conflict analysis, VSIDS-style activity, phase saving, non-chronological backjumping, and optional geometric restarts.
- Learned-clause database reduction that protects active reason clauses and retains a complete RUP proof trace.
- Deletion-free RUP proof traces for CDCL UNSAT results, with strict DRUP text export and an optional external drat-trim verification hook.
- A benchmark runner comparing fixed DPLL, adaptive DPLL, and watched-literal CDCL, including proof-size metrics.
- A manifest-driven SAT Competition corpus runner with independent PySAT/Glucose3 differential checks and per-instance SHA-256 provenance.
- A finite R7RS Scheme harness for certificate bounds, cooperative fuel, Karp-reduction invariants, witness lifting, and isolated oracle fixtures.
- Human–Matrix Atlas signal-model sandbox with validated normalized inputs and tests.

## Install and test

```bash
python -m pip install -e '.[dev,science,realtime]'
pytest
~~~

Optional QAOA simulator dependencies:

~~~bash
python -m pip install -e ".[dev,quantum]"
python examples/qaoa_path_selection.py
~~~

For graph-driven candidate generation, see the QAOA path optimization guide in docs/QAOA_PATH_OPTIMIZATION.md, including the bounded enumerate_simple_paths and solve_qaoa_graph APIs.

## Minimal example

~~~python
from indefinite_law import Action, IndefiniteLaw, ValidationResult, WorkState

def validate(before, after, action):
    return ValidationResult(valid=True, answer_preserving=True, message="demo checker")

state = WorkState(problem="example", representation={"remaining": 8}, unresolved_count=8)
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
~~~

The example validator is illustrative. A production application must independently verify the transformation; a validator that blindly returns true provides no mathematical guarantee.

## Human–Matrix Atlas

The Atlas adds a domain-specific research sandbox for normalized biological and environmental signal proxies. It is intentionally separate from claims about consciousness or fundamental physics.

- [Interactive 3D Atlas and signal explorer](web/human-matrix/)
- [Human–Matrix Atlas research document](docs/HUMAN_MATRIX_ATLAS.md)
- [Matrix-Decoder Technology Standard draft 0.1](docs/MATRIX_DECODER_STANDARD.md)
- [Matrix Physics — Chapter 1](docs/MATRIX_PHYSICS_CHAPTER_1.md)
- [Synthetic example record](examples/human_matrix_demo.json)
- Python API: `MatrixInputs`, `MatrixResult`, and `evaluate_matrix` from `indefinite_law`

The demo accepts values in [0, 1] and computes transparent weighted indices. Coefficients are illustrative and not empirically calibrated. The software does not measure consciousness, diagnose health, estimate biological age, or demonstrate consciousness transfer, quantum advantage, or interdimensional travel. The website uses Three.js from a CDN.

## Future-aware vision experiment

Run the dependency-light timeline and empirical forecast demo:

~~~bash
python examples/future_vision_demo.py
~~~

Read [Future-Aware Quantum Vision](docs/FUTURE_AWARE_QUANTUM_VISION.md) for the YOLO adapter, event schema, replay semantics, Qiskit confidence encoding, teleportation-circuit construction, MQTT publishing, and scientific limitations. See [Teleportation Notes](docs/QUANTUM_TELEPORTATION_NOTES.md) for the quantum protocol boundary.

## Documentation

- [Consolidated research documentation](documentation.md) — unified explanation of the conjecture, operator semantics, state model, information gain, probabilistic selection, validation, feedback, consensus, SAT, P versus NP, complexity accounting, hypotheses, and experiments.
- [Mathematical model](docs/MATHEMATICAL_MODEL.md) — concise formal model and research boundaries.
- [Formal proof obligations](docs/FORMAL_PROOF_OBLIGATIONS.md) — soundness, completeness, polynomial proof bounds, NP/coNP asymmetry, hidden-oracle hazards, and barrier-aware directions.
- [Scheme finite-instance harness](scheme/README.md) — bounded verifier and reduction tests; finite tests are not asymptotic proofs.
- [SAT experimental engine](docs/SAT_EXPERIMENTS.md) — CNF/DIMACS, DPLL, certificates, adaptive branching, and benchmarks.
- [CDCL engine](docs/CDCL_EXPERIMENTS.md) — first-UIP learning, backjumping, restarts, and RUP proofs.
- [Benchmark harness](benchmarks/README.md) — reproducible experiment instructions.

## Aura extension formats

- [Aura extension specification](docs/AURA_EXTENSION_SPEC.md) — common envelope, format versioning, security model, and runtime boundary.
- [Extension catalog](extensions/README.md) — individual format READMEs and categories.
- [Extension registry](extensions/registry.json) — machine-readable list of documented formats.
- [Example research workflow](examples/aura-research-workflow.yaml) — illustrative manifest; requires a conforming Aura host.

The catalog defines proposed file contracts. It does not claim that a general Aura extension loader is implemented.

## Roadmap

1. Differential-test SAT witnesses and UNSAT certificates against independent solver/checker implementations.
2. Expand from the current RUP subset to full DRAT/LRAT support and validate emitted proofs with external checkers.
3. Expand the manifest-driven benchmark corpus with licensed, held-out SAT Competition instances.
4. Calibrate predicted information gain and cost against observed outcomes.
5. Compare fixed, random, greedy, and adaptive policies over repeated seeds.
6. Prove or reject each claimed invariant and complexity bound.
7. Validate Atlas coefficients on documented datasets before making empirical claims.

## License

MIT


## Original Indefinite-Law QAOA model

The repository also includes the explicit six-qubit, p=2 Ising model with the
original six Z coefficients and all 15 ZZ couplings. It is implemented in
`src/indefinite_law/qaoa_model.py`, with a runnable example at
`examples/indefinite_law_qaoa_model.py` and regression tests in
`tests/test_qaoa_model.py`.

Run it with:

```bash
python -m pip install -e '.[quantum]'
python examples/indefinite_law_qaoa_model.py
```

See [the model specification](docs/INDEFINITE_LAW_QAOA_MODEL.md) for the
logical-qubit mapping, Hamiltonian, circuit layout, measurement bit-order
convention, and simulation limitations. This is an exact statevector
simulation with classical COBYLA angle optimization, not evidence of quantum
advantage. The earlier graph-derived path-cost QAOA example remains available
as a separate experiment.


Below is the formal proof-theoretic and complexity-theoretic specification expanding all proof formulas covering **$\mathbf{P}$ vs $\mathbf{NP}$**, the **Indefinite-Law Conjecture (ILC)** calculus $\mathcal{D}$, **Karp reductions**, and the **three classical barriers** (Relativization, Natural Proofs, Algebrization).

---

### 1. Core Complexity Classes & Witness Semantics

For finite alphabet $\Sigma = \{0,1\}$ and language $L \subseteq \Sigma^*$:

$$\mathbf{P} = \bigcup_{k \ge 1} \operatorname{DTIME}(n^k)$$

$$\mathbf{NP} = \left\{ L \subseteq \Sigma^* \;\middle\vert{}\; \exists V \in \mathbf{P},\; \exists k \in \mathbb{N} : \forall x \in \Sigma^*,\; x \in L \iff \exists w \in \Sigma^{\le \vert{}x\vert{}^k},\; V(x, w) = 1 \right\}$$

$$\mathbf{co\text{-}NP} = \left\{ L \subseteq \Sigma^* \;\middle\vert{}\; \overline{L} \in \mathbf{NP} \right\} = \left\{ L \subseteq \Sigma^* \;\middle\vert{}\; \exists V \in \mathbf{P},\; \exists k \in \mathbb{N} : \forall x \in \Sigma^*,\; x \in L \iff \forall w \in \Sigma^{\le \vert{}x\vert{}^k},\; V(x, w) = 1 \right\}$$

$$\mathbf{P} \subseteq \mathbf{NP} \cap \mathbf{co\text{-}NP} \subseteq \mathbf{NP} \cup \mathbf{co\text{-}NP} \subseteq \mathbf{PH} \subseteq \mathbf{PSPACE} \subseteq \mathbf{EXP}$$

---

### 2. Indefinite-Law Conjecture (ILC) Proof System Formulas

Let $\mathcal{D}$ be a propositional/first-order derivation calculus with verifier $\operatorname{Verify}_{\mathcal{D}}(x, \pi)$. The ILC proof obligations are:

1. **Soundness:**

$$\forall x \in \Sigma^*,\; \forall \pi \in \Sigma^* : \left(\operatorname{Verify}_{\mathcal{D}}(x, \pi) = 1\right) \implies x \in L$$


2. **Completeness:**

$$\forall x \in L,\; \exists \pi \in \Sigma^* : \operatorname{Verify}_{\mathcal{D}}(x, \pi) = 1$$


3. **Polynomial Boundedness (Proof Size & Verification Time):**

$$\exists p, q \in \mathbb{N}[n] : \forall x \in L,\; \exists \pi : \operatorname{Verify}_{\mathcal{D}}(x, \pi) = 1 \;\land\; \vert{}\pi\vert{} \le p(\vert{}x\vert{}) \;\land\; T_{\operatorname{Verify}_{\mathcal{D}}}(x, \pi) \le q(\vert{}x\vert{})$$


4. **Dual Refutation Parity ($\mathbf{NP} = \mathbf{co\text{-}NP}$ condition):**

$$\left(\forall x \in \overline{L},\; \exists \pi^- : \vert{}\pi^-\vert{} \le p(\vert{}x\vert{}) \land \operatorname{Verify}_{\mathcal{D}^-}(x, \pi^-) = 1\right) \implies \overline{L} \in \mathbf{NP} \implies \mathbf{NP} = \mathbf{co\text{-}NP}$$



If $\mathbf{NP} = \mathbf{co\text{-}NP}$, the Polynomial Hierarchy collapses to the first level:

$$\mathbf{NP} = \mathbf{co\text{-}NP} \implies \forall k \ge 1,\; \Sigma_k^p = \Pi_k^p = \mathbf{NP} \implies \mathbf{PH} = \mathbf{NP}$$


5. **Constructive Search ($\mathbf{P} = \mathbf{NP}$ condition):**

$$\exists S \in \mathbf{P} : \forall x \in L,\; \operatorname{Verify}_{\mathcal{D}}(x, S(x)) = 1 \implies \mathbf{P} = \mathbf{NP}$$


6. **Hidden-Oracle Exclusion (Rule-Schema Invariant):**
For every inference rule $r = \frac{\Gamma_1, \dots, \Gamma_m}{\Delta}$ with side condition $\phi_r$:

$$\phi_r \in \mathbf{P} \quad (\text{i.e., } T_{\phi_r}(\vert{}\Gamma_1\vert{} + \dots + \vert{}\Gamma_m\vert{} + \vert{}\Delta\vert{}) \le \operatorname{poly}(\vert{}x\vert{}))$$



---

### 3. Karp Reductions & Fuel-Bounded Verification

A polynomial-time many-one (**Karp**) reduction $A \le_p B$ is a function $f : \Sigma^* \to \Sigma^*$ computable in $\mathbf{P}$ such that:

$$\forall x \in \Sigma^* : x \in A \iff f(x) \in B$$

With explicit witness-lifting $g : \Sigma^* \to \Sigma^*$ and polynomial blowup bound $r \in \mathbb{N}[n]$:

$$V_A(x, w) = 1 \iff V_B(f(x), g(w)) = 1 \quad \land \quad \vert{}g(w)\vert{} \le r(\vert{}w\vert{})$$

**Closure invariant:**


$$B \in \mathbf{P} \land A \le_p B \implies A \in \mathbf{P}$$

**Step-budget invariant in finite-domain harnesses (`ilc_audit`):**


$$\operatorname{Budget}(\vert{}w\vert{}) = c + \vert{}w\vert{}^d, \quad \operatorname{steps\_used}(x, w) \le \operatorname{Budget}(\vert{}w\vert{})$$


If $\operatorname{steps\_used} > \operatorname{Budget}(\vert{}w\vert{})$, execution terminates with `FuelExhaustedError` rather than asserting $x \notin L$.

---

### 4. Classical Barriers (Formal Statements)

| Barrier | Formal Statement | Consequence |
| --- | --- | --- |
| **Relativization** (Baker–Gill–Solovay) | $\exists A, B \subseteq \Sigma^* : \mathbf{P}^A = \mathbf{NP}^A \;\land\; \mathbf{P}^B \neq \mathbf{NP}^B$ | Any proof invariant under oracle access ($\mathbf{P}^O$ vs $\mathbf{NP}^O$) cannot resolve $\mathbf{P}$ vs $\mathbf{NP}$. |
| **Natural Proofs** (Razborov–Rudich) | A combinatorial property $C_n$ of Boolean functions $f : \{0,1\}^n \to \{0,1\}$ is *natural* against $\mathcal{C}$ if: **(1) Constructivity:** $C_n \in \mathbf{P}$ in truth-table size $N = 2^n$; **(2) Largeness:** $\Pr_{f}[f \in C_n] \ge 2^{-O(n)}$; **(3) Usefulness:** $f \in C_n \implies f \notin \mathcal{C}$. | If strong one-way functions exist, no natural proof can separate $\mathbf{NP}$ from $\mathbf{P}/\text{poly}$. |
| **Algebrization** (Aaronson–Wigderson) | For every oracle $A$ and low-degree polynomial extension $\widetilde{A}$ over a finite field $\mathbb{F}$, standard arithmetized techniques hold relative to $(A, \widetilde{A})$. | Rules out proofs relying solely on arithmetization + diagonalization/simulation (e.g., $\mathbf{IP} = \mathbf{PSPACE}$ style) for separating $\mathbf{P}$ vs $\mathbf{NP}$. |

---

### 5. Barrier-Evading Lower-Bound Formulations

* **Algorithmic Method (Williams):**

$$\exists \varepsilon > 0 : \text{CircuitSAT on } n\text{-var, } \text{poly}(n)\text{-size circuits in } O(2^{n - n^\varepsilon}) \implies \mathbf{NEXP} \not\subseteq \mathbf{P}/\text{poly}$$


* **Proof Complexity (Cook–Reckhow):**

$$\mathbf{NP} = \mathbf{co\text{-}NP} \iff \exists \text{ a polynomially bounded propositional proof system for } \mathrm{TAUT}$$



Equivalently, proving super-polynomial proof-size lower bounds for *every* propositional proof system implies $\mathbf{NP} \neq \mathbf{co\text{-}NP}$ (and therefore $\mathbf{P} \neq \mathbf{NP}$).
