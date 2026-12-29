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
