"""Human–Matrix Atlas: measurable-signal sandbox, not a consciousness detector."""
from __future__ import annotations
from dataclasses import dataclass
from math import isfinite
from typing import Mapping

@dataclass(frozen=True)
class MatrixInputs:
    """Normalized experimental proxies in [0, 1], supplied by user or sensor adapter."""
    neural_activity: float
    cellular_energy: float
    cardiac_activity: float
    sensory_signal: float
    environmental_em: float
    environmental_noise: float
    gravity_reference: float
    entropy_proxy: float

    def __post_init__(self) -> None:
        for name, value in self.as_dict().items():
            if not isfinite(value) or not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be finite and between 0 and 1")

    def as_dict(self) -> dict[str, float]:
        return {name: getattr(self, name) for name in (
            "neural_activity", "cellular_energy", "cardiac_activity", "sensory_signal",
            "environmental_em", "environmental_noise", "gravity_reference", "entropy_proxy"
        )}

@dataclass(frozen=True)
class MatrixResult:
    body_signal_index: float
    environment_index: float
    decoder_alignment_index: float
    modeled_reality_index: float
    uncertainty: str
    components: Mapping[str, float]

def _clamp(value: float) -> float:
    return min(1.0, max(0.0, value))

def evaluate(inputs: MatrixInputs) -> MatrixResult:
    """Run a transparent toy model; outputs are not diagnoses or consciousness measures."""
    body = (0.30 * inputs.neural_activity + 0.25 * inputs.cellular_energy
            + 0.25 * inputs.cardiac_activity + 0.20 * inputs.sensory_signal)
    environment = (0.40 * inputs.environmental_em + 0.35 * inputs.environmental_noise
                   + 0.25 * inputs.gravity_reference)
    alignment = _clamp(0.65 * body + 0.20 * (1.0 - inputs.entropy_proxy)
                       + 0.15 * (1.0 - environment))
    reality = _clamp(0.55 * alignment + 0.25 * body + 0.20 * (1.0 - environment))
    return MatrixResult(
        round(_clamp(body), 6), round(_clamp(environment), 6),
        round(alignment, 6), round(reality, 6),
        "illustrative; validate weights against a defined dataset",
        inputs.as_dict(),
    )
