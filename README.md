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
- Tests for the core mathematical and runtime contracts.

## Install and test

~~~bash
python -m pip install -e ".[dev]"
pytest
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

## Roadmap

1. Define domain-specific state and action schemas.
2. Implement independently checkable validators for concrete problem families (beginning with SAT).
3. Measure discovery, selection, transformation, validation, and coordination costs separately.
4. Compare adaptive selection against deterministic baselines.
5. Test adversarial and structurally difficult SAT instances.
6. Prove or reject each claimed invariant and complexity bound.

## License

MIT
