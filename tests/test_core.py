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


def test_probabilities_sum_to_one_and_prefer_efficiency():
    law = IndefiniteLaw(validator)
    actions = [Action("weak", lambda s: s, 1, 10), Action("strong", lambda s: s, 4, 1)]
    probs = law.probabilities(actions)
    assert sum(probs) == pytest.approx(1)
    assert probs[1] > probs[0]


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
