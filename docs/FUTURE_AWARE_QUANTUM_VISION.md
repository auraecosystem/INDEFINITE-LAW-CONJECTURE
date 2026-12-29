# Future-Aware Quantum Vision and Timeline Simulation

This module extends the Indefinite Law research framework with a modular
computer-vision event pipeline. It is designed for experiments, not as a claim
of physical time travel or quantum advantage.

## Architecture

```text
Camera / video
    |
    v
YOLO object detector (classical perception)
    |
    v
DetectionEvent ----------------------> Append-only JSONL timeline
    |                                         |
    |                                         v
    |                                  Replay / historical analysis
    |                                         |
    v                                         v
Optional Qiskit circuit                Empirical transition forecast
    |                                         |
    +-------------------+---------------------+
                        v
               Aura event envelope
                        |
              MQTT / HTTP adapter
                        |
                 IoT / AI agents
```

## Components

- **Perception:** Ultralytics YOLO supplies labels, confidence values and
  bounding boxes. Detection remains classical.
- **Timeline:** `TimelineStore` persists timestamped detections in JSON Lines
  format and supports deterministic time-window replay.
- **Future branches:** `forecast_next` estimates the next label from empirical
  one-step transition frequencies. Probabilities are conditional frequencies,
  not certainty. A production forecast should include camera context, time,
  object tracks, calibration, drift checks and held-out evaluation.
- **Qiskit encoding:** `build_confidence_circuit(p)` prepares
  `sqrt(1-p)|0> + sqrt(p)|1>`, so ideal measurement yields 1 with probability
  p. This is an encoding demonstration; it does not improve YOLO.
- **Teleportation:** `build_teleportation_circuit(theta)` builds the standard
  three-qubit protocol. Alice and Bob share an entangled Bell pair; Alice's
  Bell measurements produce two classical bits; Bob applies conditional X/Z
  corrections. The circuit simulates the protocol locally. Physical quantum
  teleportation requires a quantum communication link and classical side
  channel.
- **Aura / MQTT:** `make_event_payload` creates a versioned classical JSON
  event. `MqttEventPublisher` publishes that event to a broker. It does not
  transmit a qubit or a quantum state.

## Install

Base package (timeline and forecast only):

```bash
python -m pip install -e .
python examples/future_vision_demo.py
```

Optional integrations:

```bash
python -m pip install -e ".[vision,quantum,iot]"
```

Camera dependencies include OpenCV and Ultralytics. Qiskit is only needed to
construct circuits; install Qiskit Aer separately if you want local shot-based
simulation. MQTT support uses Paho.

## YOLO adapter sketch

```python
import time
import cv2
from ultralytics import YOLO
from indefinite_law.future_vision import (
    DetectionEvent, TimelineStore, forecast_next, make_event_payload,
)

model = YOLO("yolov8n.pt")
timeline = TimelineStore("data/camera.jsonl")
capture = cv2.VideoCapture(0)

try:
    while True:
        ok, frame = capture.read()
        if not ok:
            break
        for result in model(frame, conf=0.7, iou=0.6):
            for box in result.boxes:
                class_id = int(box.cls[0])
                event = DetectionEvent(
                    timestamp=time.time(),
                    label=model.names[class_id],
                    confidence=float(box.conf[0]),
                    bbox=tuple(int(v) for v in box.xyxy[0]),
                )
                timeline.append(event)
                forecast = forecast_next(timeline.load())
                payload = make_event_payload(event, forecast=forecast)
                # Send payload to Aura or MQTT here; add rate limiting.
finally:
    capture.release()
```

Do not publish an actuator command for every video frame. Add object tracking,
event debouncing, an explicit policy layer, device allowlists, and a safe
fallback before connecting real lights, locks, alarms or other actuators.

## Time semantics and scientific limits

"Past" means recorded events that can be replayed. "Present" means the current
sensor observation. "Future" means a model-generated distribution over
possible next events, evaluated against later observations. The system cannot
observe an actual future, alter past events, or send information backwards in
time.

Quantum teleportation transfers an unknown quantum state using shared
entanglement plus classical communication. It does not teleport objects,
decisions without classical bits, or information faster than light. Sending
MQTT JSON is ordinary classical networking. No quantum speedup is claimed.

## Research questions

1. Does temporal context improve event prediction over a frequency baseline?
2. Are forecast probabilities calibrated on held-out camera sessions?
3. Does the quantum encoding provide any measurable value beyond classical
   sampling for this workload?
4. Can end-to-end latency, energy, network overhead and false-action rates be
   measured against a classical baseline?
5. Can the policy layer preserve safety invariants under missing or stale data?
