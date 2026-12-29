"""Future-aware vision primitives for the Indefinite Law research framework.

The module keeps classical perception, empirical forecasting, quantum-circuit
experiments, and transport adapters separate. Forecasts are estimates, not
knowledge of the future. MQTT transports classical events; it is not a
quantum channel.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import math
from pathlib import Path
from typing import Any, Iterable


@dataclass(frozen=True)
class DetectionEvent:
    timestamp: float
    label: str
    confidence: float
    source: str = "camera-0"
    bbox: tuple[int, int, int, int] | None = None

    def __post_init__(self) -> None:
        if not self.label.strip():
            raise ValueError("label must not be empty")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0 and 1")

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        if self.bbox is not None:
            data["bbox"] = list(self.bbox)
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DetectionEvent":
        bbox = data.get("bbox")
        return cls(
            timestamp=float(data["timestamp"]),
            label=str(data["label"]),
            confidence=float(data["confidence"]),
            source=str(data.get("source", "camera-0")),
            bbox=tuple(int(v) for v in bbox) if bbox is not None else None,
        )


class TimelineStore:
    """Append-only JSONL event history with deterministic replay."""

    def __init__(self, path: str | Path = "data/timeline.jsonl") -> None:
        self.path = Path(path)

    def append(self, event: DetectionEvent) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(event.to_dict(), separators=(",", ":")) + "\n")

    def load(self) -> list[DetectionEvent]:
        if not self.path.exists():
            return []
        events: list[DetectionEvent] = []
        with self.path.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, 1):
                if line.strip():
                    try:
                        events.append(DetectionEvent.from_dict(json.loads(line)))
                    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
                        raise ValueError(f"Invalid timeline record at line {line_number}") from exc
        return events

    def replay(self, start: float | None = None, end: float | None = None) -> list[DetectionEvent]:
        return [
            event for event in self.load()
            if (start is None or event.timestamp >= start)
            and (end is None or event.timestamp <= end)
        ]


@dataclass(frozen=True)
class FutureBranch:
    label: str
    probability: float
    evidence_count: int


def forecast_next(
    history: Iterable[DetectionEvent],
    *,
    after_label: str | None = None,
    limit: int = 5,
) -> list[FutureBranch]:
    """Estimate the next observed label using empirical one-step transitions.

    This is a transparent frequency baseline, not a quantum speedup or
    physical prediction. Events are ordered by timestamp before transitions
    are counted.
    """
    if limit < 1:
        raise ValueError("limit must be positive")
    events = sorted(history, key=lambda event: event.timestamp)
    if len(events) < 2:
        return []
    transitions: dict[str, Counter[str]] = defaultdict(Counter)
    for previous, current in zip(events, events[1:]):
        transitions[previous.label][current.label] += 1
    context = after_label or events[-1].label
    counts = transitions.get(context, Counter())
    total = sum(counts.values())
    if not total:
        return []
    return [
        FutureBranch(label=name, probability=count / total, evidence_count=count)
        for name, count in counts.most_common(limit)
    ]


def build_confidence_circuit(confidence: float):
    """Prepare a qubit whose ideal measurement probability for |1> is confidence.

    Requires the optional Qiskit dependency. This circuit is an experiment in
    encoding a classical score; it does not improve the detector's accuracy.
    """
    if not 0.0 <= confidence <= 1.0:
        raise ValueError("confidence must be between 0 and 1")
    try:
        from qiskit import QuantumCircuit
    except ImportError as exc:
        raise RuntimeError("Install the quantum extra: pip install 'indefinite-law[quantum]'") from exc
    circuit = QuantumCircuit(1, 1)
    theta = 2.0 * math.asin(math.sqrt(confidence))
    circuit.ry(theta, 0)
    circuit.measure(0, 0)
    return circuit


def build_teleportation_circuit(theta: float = math.pi / 3):
    """Build the textbook 1-qubit teleportation protocol in Qiskit.

    Qubit 0 carries |psi> = Ry(theta)|0>; qubits 1 and 2 form a Bell pair.
    Bell-basis measurements produce two classical bits. Conditional X/Z
    corrections reconstruct the input state on qubit 2. The returned circuit
    is a local simulator experiment, not a network quantum link.
    """
    try:
        from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
    except ImportError as exc:
        raise RuntimeError("Install the quantum extra: pip install 'indefinite-law[quantum]'") from exc
    data = QuantumRegister(1, "input")
    alice = QuantumRegister(1, "alice")
    bob = QuantumRegister(1, "bob")
    measurements = ClassicalRegister(2, "bell")
    circuit = QuantumCircuit(data, alice, bob, measurements)
    circuit.ry(theta, data[0])
    circuit.h(alice[0])
    circuit.cx(alice[0], bob[0])
    circuit.cx(data[0], alice[0])
    circuit.h(data[0])
    circuit.measure(data[0], measurements[0])
    circuit.measure(alice[0], measurements[1])
    with circuit.if_test((measurements[1], 1)):
        circuit.x(bob[0])
    with circuit.if_test((measurements[0], 1)):
        circuit.z(bob[0])
    circuit.barrier()
    return circuit


def make_event_payload(
    event: DetectionEvent,
    *,
    forecast: list[FutureBranch] | None = None,
    device_id: str = "aura-vision-node",
) -> dict[str, Any]:
    """Create a transport-safe classical event for Aura, MQTT, or another agent."""
    return {
        "schema": "aura.future-vision.event.v1",
        "device_id": device_id,
        "observed_at": datetime.fromtimestamp(event.timestamp, tz=timezone.utc).isoformat(),
        "detection": event.to_dict(),
        "forecast": [asdict(branch) for branch in (forecast or [])],
        "semantics": {
            "forecast": "empirical estimate from recorded transitions",
            "quantum": "optional local circuit experiment; not a source of future knowledge",
            "transport": "classical event payload",
        },
    }


class MqttEventPublisher:
    """Optional MQTT adapter; publishes classical JSON, never quantum states."""

    def __init__(self, host: str, port: int = 1883, topic: str = "aura/vision/events") -> None:
        try:
            import paho.mqtt.client as mqtt
        except ImportError as exc:
            raise RuntimeError("Install MQTT support: pip install 'indefinite-law[iot]'") from exc
        self.topic = topic
        self.client = mqtt.Client()
        self.client.connect(host, port)
        self.client.loop_start()

    def publish(self, payload: dict[str, Any]) -> None:
        info = self.client.publish(self.topic, json.dumps(payload), qos=1)
        info.wait_for_publish()

    def close(self) -> None:
        self.client.loop_stop()
        self.client.disconnect()
