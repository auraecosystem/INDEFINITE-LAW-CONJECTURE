"""Run an empirical timeline/forecast demo without camera or quantum hardware."""
from time import time

from indefinite_law.future_vision import (
    DetectionEvent,
    TimelineStore,
    forecast_next,
    make_event_payload,
)

store = TimelineStore("data/demo_timeline.jsonl")
now = time()
sample = [
    DetectionEvent(now - 30, "person", 0.96, "camera-lobby"),
    DetectionEvent(now - 20, "door", 0.91, "camera-lobby"),
    DetectionEvent(now - 10, "person", 0.94, "camera-lobby"),
]
for event in sample:
    store.append(event)

history = store.load()
branches = forecast_next(history)
latest = history[-1]
print(make_event_payload(latest, forecast=branches))
print("Replay:", [event.to_dict() for event in store.replay()])
