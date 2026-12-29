"""Core state-transition, action-selection, and validation primitives."""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from decimal import Decimal, localcontext
from math import exp, isfinite, log1p, log
from random import Random
from types import MappingProxyType
from typing import Callable, Iterable, Mapping, Optional, Protocol, Sequence


def _freeze(value):
    """Recursively freeze built-in containers used as state representations.

    Custom objects are accepted as-is and must themselves be immutable.
    """
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, list):
        return tuple(_freeze(item) for item in value)
    if isinstance(value, tuple):
        return tuple(_freeze(item) for item in value)
    if isinstance(value, set):
        return frozenset(_freeze(item) for item in value)
    if isinstance(value, bytearray):
        return bytes(value)
    return value


@dataclass(frozen=True)
class WorkState:
    """Problem snapshot. Built-in representation containers are recursively frozen."""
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
        object.__setattr__(self, "representation", _freeze(self.representation))
        object.__setattr__(self, "knowledge", tuple(self.knowledge))
        object.__setattr__(self, "feedback", tuple(self.feedback))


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
    """Compute log2(before/after), retaining precision for near-equal large integers."""
    if before_count <= 0 or after_count <= 0:
        raise ValueError("counts must both be positive")
    if after_count > before_count:
        raise ValueError("a reduction cannot increase the unresolved count")
    delta = before_count - after_count
    if delta <= after_count:
        # Float division can underflow to zero for exact ratios such as 2 / 10**324.
        # Decimal preserves the ratio until the final float conversion.
        precision = max(50, int(after_count.bit_length() * 0.30103) + 30)
        with localcontext() as context:
            context.prec = precision
            ratio = Decimal(delta) / Decimal(after_count)
            if ratio < Decimal("0.1"):
                # A direct Decimal(1) + ratio would round back to 1 when ratio
                # is far smaller than the active precision. Evaluate ln(1+x)
                # by its alternating series without losing the leading term.
                term = total = ratio
                denominator = 2
                tolerance = Decimal(1).scaleb(-precision + 5)
                while True:
                    term *= ratio
                    contribution = term / denominator
                    if contribution == 0 or abs(contribution) < abs(total) * tolerance:
                        break
                    total += -contribution if denominator % 2 == 0 else contribution
                    denominator += 1
                natural_gain = total
            else:
                natural_gain = (Decimal(1) + ratio).ln()
            return float(natural_gain / Decimal(2).ln())
    return (log(before_count) - log(after_count)) / log(2)


def consensus_rate(rates: Sequence[float], tolerance: float = 1e-9) -> ConsensusReport:
    """Summarize reported rates; agreement is not a correctness proof."""
    if not rates:
        raise ValueError("at least one rate is required")
    if tolerance < 0 or not isfinite(tolerance) or any(not isfinite(x) for x in rates):
        raise ValueError("rates and tolerance must be finite; tolerance must be non-negative")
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
        evaluations = []
        for action in actions:
            efficiency = action.estimated_information_gain / action.estimated_cost
            if not isfinite(efficiency):
                raise ValueError(f"estimated efficiency for {action.name!r} is not finite")
            evaluations.append(ActionEvaluation(action, efficiency))
        return evaluations

    def probabilities(self, actions: Sequence[Action]) -> list[float]:
        if not actions:
            raise ValueError("at least one candidate action is required")
        scores = [e.efficiency for e in self.evaluate(actions)]
        # Subtract the maximum score before scaling: stable standard softmax.
        peak = max(scores)
        weights = [exp((score - peak) / self.temperature) for score in scores]
        total = sum(weights)
        return [weight / total for weight in weights]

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

        # Actions may return a fresh state with default-empty history. Preserve the
        # prior history, while avoiding duplication when the action copied its prefix.
        new_knowledge = after.knowledge[len(state.knowledge):] if after.knowledge[:len(state.knowledge)] == state.knowledge else after.knowledge
        new_feedback = after.feedback[len(state.feedback):] if after.feedback[:len(state.feedback)] == state.feedback else after.feedback
        after = replace(
            after,
            knowledge=state.knowledge + new_knowledge + (f"validated:{action.name}",),
            feedback=state.feedback + new_feedback + (result.message or "validated transition",),
        )
        return StepRecord(state, after, action.name,
                          action.estimated_information_gain / action.estimated_cost, result)
