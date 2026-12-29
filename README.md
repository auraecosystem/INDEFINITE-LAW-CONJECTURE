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
- A gate-level QAOA path-selection experiment using a one-hot QUBO, RZ/RZZ cost layers, and an RX mixer.
- Regression tests for numerical stability, immutable state snapshots, CNF parsing, SAT witnesses, UNSAT proofs, adaptive behavior, and QAOA circuit construction.

## Install and test

Core package and SAT experiments:

~~~bash
python -m pip install -e ".[dev]"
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

## Documentation

- [Consolidated research documentation](documentation.md) — the unified explanation of the conjecture, operator semantics, state model, information gain, probabilistic selection, validation, feedback, consensus, SAT, P versus NP, complexity accounting, research hypotheses, and experimental program.
- [Mathematical model](docs/MATHEMATICAL_MODEL.md) — concise formal model and research boundaries.
- [SAT experimental engine](docs/SAT_EXPERIMENTS.md) — CNF/DIMACS, DPLL, certificate checking, adaptive branching, and benchmark methodology.
- [QAOA path-selection experiment](docs/QAOA_PATH_SELECTION.md) — QUBO derivation, gate-level circuit, optimizer, output interpretation, and limitations.
- [Benchmark harness](benchmarks/README.md) — reproducible experiment instructions.

## Roadmap

1. Differential-test SAT witnesses and UNSAT certificates against independent solver/checker implementations.
2. Add CDCL, learned clauses, and a standard proof format such as DRAT/LRAT.
3. Build a larger held-out benchmark corpus, including structured and adversarial instances.
4. Calibrate predicted information gain and cost against observed outcomes.
5. Compare fixed, random, greedy, and adaptive policies over repeated seeds.
6. Prove or reject each claimed invariant and complexity bound.
7. Compare QAOA distributions and runtime against exact classical enumeration and other classical optimizers across larger path-selection instances.

## License

MIT
