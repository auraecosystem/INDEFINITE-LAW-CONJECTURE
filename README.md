# INDEFINITE-LAW-CONJECTURE

**A research implementation of an adaptive, probabilistic, validated problem-solving framework.**

The project formalizes the proposed indefinite-law operator, written `*`, as a state-transition system. It explores adaptive method selection, estimated information gain per computational cost, probabilistic action selection, validation gates, feedback, and rate consensus.

> **Research boundary:** this repository does not claim a polynomial-time algorithm for arbitrary SAT, a proof of P = NP, or a universal solver. The probability policy is a heuristic. Any complexity claim must include the cost of method discovery, scoring, validation, and coordination.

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
- A benchmark runner for fixed DPLL versus adaptive selection.
- Future-aware vision primitives: timestamped detection events, JSONL replay, empirical next-event forecasts, optional Qiskit circuits, and MQTT event publishing.
- Regression tests for core invariants, SAT certificates, timeline persistence, forecasting, and optional quantum dependency handling.

## Install and test

~~~bash
python -m pip install -e ".[dev]"
pytest
~~~

Optional AI/IoT/quantum integrations:

~~~bash
python -m pip install -e ".[vision,quantum,iot]"
~~~

The camera integration uses OpenCV and Ultralytics YOLO. Qiskit circuit construction is optional. The MQTT adapter publishes classical JSON events; it does not transmit quantum states.

## Minimal example

~~~python
from indefinite_law import Action, IndefiniteLaw, ValidationResult, WorkState

def validate(before, after, action):
    # Replace this demonstration with a domain-specific proof/checker.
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
engine = IndefiniteLaw(validate)
record = engine.step(state, [action])
print(record.after)
~~~

The example validator is intentionally illustrative. A production application must independently verify the transformation; a validator that blindly returns true provides no mathematical guarantee.

## Future-aware vision experiment

Run the dependency-light timeline and empirical forecast demo:

~~~bash
python examples/future_vision_demo.py
~~~

Read [Future-Aware Quantum Vision](docs/FUTURE_AWARE_QUANTUM_VISION.md) for the YOLO adapter, event schema, replay semantics, Qiskit confidence encoding, teleportation-circuit construction, MQTT publishing, and scientific limitations. See [Teleportation Notes](docs/QUANTUM_TELEPORTATION_NOTES.md) for the quantum protocol boundary.

## Documentation

- [Consolidated research documentation](documentation.md) — the unified explanation of the conjecture, operator semantics, state model, information gain, probabilistic selection, validation, feedback, consensus, SAT, P versus NP, complexity accounting, research hypotheses, and experimental program.
- [Mathematical model](docs/MATHEMATICAL_MODEL.md) — concise formal model and research boundaries.
- [SAT experimental engine](docs/SAT_EXPERIMENTS.md) — CNF/DIMACS, DPLL, certificate checking, adaptive branching, and benchmark methodology.
- [Future-aware quantum vision](docs/FUTURE_AWARE_QUANTUM_VISION.md) — vision, forecasting, Qiskit, timeline replay, Aura and MQTT integration.
- [Quantum teleportation notes](docs/QUANTUM_TELEPORTATION_NOTES.md) — circuit protocol and distributed-system semantics.
- [Benchmark harness](benchmarks/README.md) — reproducible experiment instructions.

## Roadmap

1. Differential-test SAT witnesses and UNSAT certificates against independent solver/checker implementations.
2. Add CDCL, learned clauses, and a standard proof format such as DRAT/LRAT.
3. Build a larger held-out benchmark corpus, including structured and adversarial instances.
4. Calibrate predicted information gain and cost against observed outcomes.
5. Compare fixed, random, greedy, and adaptive policies over repeated seeds.
6. Evaluate temporal forecasts against held-out camera sessions and classical baselines.
7. Prove or reject each claimed invariant and complexity bound.

## License

MIT
