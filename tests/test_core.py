import pytest
from indefinite_law import Action, IndefiniteLaw, ValidationResult, WorkState, consensus_rate, information_gain_bits


def validator(before, after, action):
    return ValidationResult(True, True, "checked")


def make_state(count=16):
    return WorkState(problem="toy-sat", representation={"clauses": count}, unresolved_count=count)


def test_information_gain():
    assert information_gain_bits(16, 4) == 2
    with pytest.raises(ValueError):
        information_gain_bits(4, 8)


def test_information_gain_retains_tiny_large_integer_reduction():
    gain = information_gain_bits(10**20 + 1, 10**20)
    assert gain > 0
    assert gain == pytest.approx(1 / (10**20 * 0.6931471805599453), rel=1e-12)


def test_information_gain_handles_extreme_integer_ratios():
    assert information_gain_bits(10**1000, 1) > 3000


def test_probabilities_sum_to_one_and_prefer_efficiency():
    law = IndefiniteLaw(validator)
    actions = [Action("weak", lambda s: s, 1, 10), Action("strong", lambda s: s, 4, 1)]
    probs = law.probabilities(actions)
    assert sum(probs) == pytest.approx(1)
    assert probs[1] > probs[0]


def test_softmax_preserves_temperature_scale():
    law = IndefiniteLaw(validator, temperature=1)
    actions = [Action("one", lambda s: s, 1, 1), Action("two", lambda s: s, 2, 1)]
    probabilities = law.probabilities(actions)
    assert probabilities[1] == pytest.approx(0.7310585786)


def test_state_representation_is_recursively_immutable():
    original = {"nested": {"items": [1, 2]}}
    state = WorkState(problem="immutable", representation=original)
    original["nested"]["items"].append(3)
    assert state.representation["nested"]["items"] == (1, 2)
    with pytest.raises(TypeError):
        state.representation["new"] = "mutation"


def test_step_preserves_prior_knowledge_and_feedback():
    before = WorkState(
        problem="history",
        representation={"n": 2},
        knowledge=("earlier deduction",),
        feedback=("earlier observation",),
    )
    action = Action(
        "next",
        lambda s: WorkState(
            problem=s.problem,
            representation={"n": 1},
            iteration=s.iteration + 1,
            unresolved_count=1,
        ),
        1,
        1,
    )
    record = IndefiniteLaw(validator).step(before, [action])
    assert record.after.knowledge == ("earlier deduction", "validated:next")
    assert record.after.feedback == ("earlier observation", "checked")


def test_step_requires_validated_answer_preserving_transition():
    law = IndefiniteLaw(validator)
    action = Action("reduce", lambda s: WorkState(
        problem=s.problem, representation={"clauses": 4}, iteration=s.iteration + 1,
        unresolved_count=4), 2, 1)
    record = law.step(make_state(), [action])
    assert record.after.iteration == 1
    assert record.after.unresolved_count == 4
    assert "validated:reduce" in record.after.knowledge


def test_invalid_transition_is_rejected():
    law = IndefiniteLaw(lambda *_: ValidationResult(False, False, "bad proof"))
    action = Action("unsafe", lambda s: WorkState(
        problem=s.problem, representation=s.representation, iteration=s.iteration + 1,
        unresolved_count=s.unresolved_count), 1, 1)
    with pytest.raises(ValueError, match="rejected"):
        law.step(make_state(), [action])


def test_consensus_uses_median_and_reports_spread():
    report = consensus_rate([1.0, 1.1, 1.05], tolerance=0.2)
    assert report.median_rate == pytest.approx(1.05)
    assert report.agrees and report.participants == 3


def test_terminal_state_requires_boolean_outcome():
    with pytest.raises(ValueError):
        WorkState(problem="x", representation=None, terminal=True)
