"""Core state-transition, action-selection, and validation primitives."""
from __future__ import annotations
from dataclasses import dataclass, field, replace
from math import exp, isfinite, log2
from random import Random
from typing import Callable, Iterable, Optional, Protocol, Sequence


@dataclass(frozen=True)
class WorkState:
    """Problem snapshot. unresolved_count is optional and must be an exact known count."""
    problem: str
    representation: object
    iteration: int = 0
    unresolved_count: Optional[int] = None
    knowledge: tuple[str, ...] = ()
    feedback: tuple[str, ...] = ()
    terminal: bool = False
    outcome: Optional[bool] = None

    def __post_init__(self):
        if not self.problem.strip():
            raise ValueError("problem must be a non-empty identifier")
        if self.iteration < 0:
            raise ValueError("iteration cannot be negative")
        if self.unresolved_count is not None and self.unresolved_count < 0:
            raise ValueError("unresolved_count cannot be negative")
        if self.terminal and self.outcome is None:
            raise ValueError("a terminal state must record True (yes/SAT) or False (no/UNSAT)")
        if not self.terminal and self.outcome is not None:
            raise ValueError("a non-terminal state cannot have a final outcome")


@dataclass(frozen=True)
class ValidationResult:
    valid: bool
    answer_preserving: bool
    message: str = ""
    certificate: Optional[object] = None

    @property
    def accepted(self) -> bool:
        return self.valid and self.answer_preserving


@dataclass(frozen=True)
class Action:
    """Transformation plus estimated gain/cost; estimates are not correctness proofs."""
    name: str
    apply: Callable[[WorkState], WorkState] = field(compare=False, repr=False)
    estimated_information_gain: float
    estimated_cost: float
    description: str = ""

    def __post_init__(self):
        if not self.name.strip():
            raise ValueError("action name must be non-empty")
        if not isfinite(self.estimated_information_gain) or self.estimated_information_gain < 0:
            raise ValueError("estimated_information_gain must be finite and >= 0")
        if not isfinite(self.estimated_cost) or self.estimated_cost <= 0:
            raise ValueError("estimated_cost must be finite and > 0")


@dataclass(frozen=True)
class ActionEvaluation:
    action: Action
    efficiency: float


@dataclass(frozen=True)
class ConsensusReport:
    median_rate: float
    spread: float
    agrees: bool
    participants: int


@dataclass(frozen=True)
class StepRecord:
    before: WorkState
    after: WorkState
    action_name: str
    estimated_efficiency: float
    validation: ValidationResult


class Validator(Protocol):
    def __call__(self, before: WorkState, after: WorkState, action: Action) -> ValidationResult: ...


def information_gain_bits(before_count: int, after_count: int) -> float:
    """Exact log2 reduction for positive, known counts."""
    if before_count <= 0 or after_count <= 0:
        raise ValueError("counts must both be positive")
    if after_count > before_count:
        raise ValueError("a reduction cannot increase the unresolved count")
    return log2(before_count / after_count)


def consensus_rate(rates: Sequence[float], tolerance: float = 1e-9) -> ConsensusReport:
    """Summarize reported rates; agreement is not a correctness proof."""
    if not rates:
        raise ValueError("at least one rate is required")
    if tolerance < 0 or any(not isfinite(x) for x in rates):
        raise ValueError("rates must be finite and tolerance non-negative")
    ordered = sorted(rates)
    mid = len(ordered) // 2
    median = ordered[mid] if len(ordered) % 2 else (ordered[mid - 1] + ordered[mid]) / 2
    spread = ordered[-1] - ordered[0]
    return ConsensusReport(median, spread, spread <= tolerance, len(rates))


class IndefiniteLaw:
    """Adaptive action selection followed by mandatory problem-specific validation.

    Softmax selects using estimated information-gain-per-cost. This is an
    experimental policy, not a completeness or polynomial-time guarantee.
    """
    def __init__(self, validator: Validator, *, temperature: float = 1.0, rng: Optional[Random] = None):
        if temperature <= 0 or not isfinite(temperature):
            raise ValueError("temperature must be finite and > 0")
        self.validator = validator
        self.temperature = temperature
        self.rng = rng or Random()

    @staticmethod
    def evaluate(actions: Iterable[Action]) -> list[ActionEvaluation]:
        return [ActionEvaluation(a, a.estimated_information_gain / a.estimated_cost) for a in actions]

    def probabilities(self, actions: Sequence[Action]) -> list[float]:
        if not actions:
            raise ValueError("at least one candidate action is required")
        scores = [e.efficiency for e in self.evaluate(actions)]
        peak = max(scores)
        if peak == 0:
            return [1.0 / len(actions)] * len(actions)
        logits = [(s / peak) / self.temperature for s in scores]
        top = max(logits)
        weights = [exp(x - top) for x in logits]
        total = sum(weights)
        return [w / total for w in weights]

    def choose(self, actions: Sequence[Action]) -> Action:
        return self.rng.choices(list(actions), weights=self.probabilities(actions), k=1)[0]

    def step(self, state: WorkState, actions: Sequence[Action]) -> StepRecord:
        if state.terminal:
            raise ValueError("cannot advance a terminal state")
        action = self.choose(actions)
        after = action.apply(state)
        if not isinstance(after, WorkState):
            raise TypeError("action.apply must return WorkState")
        if after.problem != state.problem:
            raise ValueError("a transition cannot silently change problem identity")
        if after.iteration != state.iteration + 1:
            raise ValueError("each transition must increment iteration by exactly one")
        result = self.validator(state, after, action)
        if not isinstance(result, ValidationResult):
            raise TypeError("validator must return ValidationResult")
        if not result.accepted:
            raise ValueError(f"transition rejected by validator: {result.message or action.name}")
        if state.unresolved_count is not None and after.unresolved_count is not None and after.unresolved_count > state.unresolved_count:
            raise ValueError("validated reduction step increased unresolved_count")
        after = replace(after,
                        knowledge=after.knowledge + (f"validated:{action.name}",),
                        feedback=after.feedback + (result.message or "validated transition",))
        return StepRecord(state, after, action.name,
                          action.estimated_information_gain / action.estimated_cost, result)
