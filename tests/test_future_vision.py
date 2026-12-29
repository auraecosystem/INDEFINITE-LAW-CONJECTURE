import json

import pytest

from indefinite_law.future_vision import (
    DetectionEvent,
    TimelineStore,
    build_confidence_circuit,
    build_teleportation_circuit,
    forecast_next,
    make_event_payload,
)


def test_detection_event_validates_confidence():
    with pytest.raises(ValueError):
        DetectionEvent(1.0, "person", 1.1)


def test_timeline_append_load_and_replay(tmp_path):
    store = TimelineStore(tmp_path / "events.jsonl")
    first = DetectionEvent(10, "person", 0.9, bbox=(1, 2, 3, 4))
    second = DetectionEvent(20, "door", 0.8)
    store.append(first)
    store.append(second)
    assert store.load() == [first, second]
    assert store.replay(start=15) == [second]
    assert json.loads((tmp_path / "events.jsonl").read_text().splitlines()[0])["label"] == "person"


def test_forecast_uses_observed_transition_frequencies():
    events = [
        DetectionEvent(1, "person", 0.9),
        DetectionEvent(2, "door", 0.8),
        DetectionEvent(3, "person", 0.9),
        DetectionEvent(4, "door", 0.8),
        DetectionEvent(5, "person", 0.9),
        DetectionEvent(6, "window", 0.7),
    ]
    branches = forecast_next(events, after_label="person")
    assert branches[0].label == "door"
    assert branches[0].probability == pytest.approx(2 / 3)
    assert sum(branch.probability for branch in branches) == pytest.approx(1)


def test_forecast_empty_or_unknown_context_returns_no_branches():
    assert forecast_next([]) == []
    assert forecast_next([DetectionEvent(1, "person", 0.9)]) == []
    assert forecast_next(
        [DetectionEvent(1, "person", 0.9), DetectionEvent(2, "door", 0.8)],
        after_label="unknown",
    ) == []


def test_payload_marks_forecast_as_empirical():
    event = DetectionEvent(100, "person", 0.95)
    payload = make_event_payload(event)
    assert payload["schema"] == "aura.future-vision.event.v1"
    assert payload["detection"]["label"] == "person"
    assert "empirical" in payload["semantics"]["forecast"]


def test_qiskit_builders_fail_with_clear_optional_dependency_message(monkeypatch):
    # When Qiskit is absent, public APIs should explain how to install the extra.
    try:
        import qiskit  # noqa: F401
    except ImportError:
        with pytest.raises(RuntimeError, match="quantum"):
            build_confidence_circuit(0.5)
        with pytest.raises(RuntimeError, match="quantum"):
            build_teleportation_circuit()
