"""Small, deterministic checker for propositional resolution refutations.

The checker validates proof objects; it does not search for proofs or claim
polynomial proof-size bounds. Clause references are zero-based: original CNF
clauses come first, followed by derived clauses in proof-step order.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .sat import CNF


@dataclass(frozen=True)
class ResolutionStep:
    """Derive a resolvent from earlier clauses on the positive variable pivot."""

    left: int
    right: int
    pivot: int

    def __post_init__(self) -> None:
        for name, value in (("left", self.left), ("right", self.right), ("pivot", self.pivot)):
            if type(value) is not int:
                raise TypeError(f"{name} must be an integer")
        if self.left < 0 or self.right < 0:
            raise ValueError("parent clause indices must be non-negative")
        if self.left == self.right:
            raise ValueError("resolution parents must be distinct")
        if self.pivot <= 0:
            raise ValueError("pivot must be a positive variable index")


@dataclass(frozen=True)
class ResolutionProof:
    """A sequence of resolution steps and the index of its empty conclusion."""

    steps: tuple[ResolutionStep, ...]
    final_clause_index: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "steps", tuple(self.steps))
        if type(self.final_clause_index) is not int:
            raise TypeError("final_clause_index must be an integer")
        if self.final_clause_index < 0:
            raise ValueError("final_clause_index must be non-negative")
        if any(not isinstance(step, ResolutionStep) for step in self.steps):
            raise TypeError("steps must contain only ResolutionStep objects")


def _canonical_clause(clause: tuple[int, ...]) -> tuple[int, ...]:
    """Remove duplicate literals and use deterministic numeric ordering."""
    return tuple(sorted(set(clause), key=lambda literal: (abs(literal), literal < 0)))


def verify_resolution_proof(
    cnf: CNF,
    proof: object,
    *,
    max_steps: Optional[int] = None,
) -> bool:
    """Check a resolution refutation ending in the empty clause.

    A step may cite only original clauses or earlier derived clauses. Its
    resolvent must be exactly the union of the two parents after removing the
    selected complementary pivot literals. This checks a supplied proof; it
    does not perform proof search or establish polynomial proof-size bounds.
    """
    if not isinstance(cnf, CNF) or not isinstance(proof, ResolutionProof):
        return False
    if max_steps is not None and (type(max_steps) is not int or max_steps < 0):
        return False
    if max_steps is not None and len(proof.steps) > max_steps:
        return False

    clauses = [_canonical_clause(clause) for clause in cnf.clauses]
    for step in proof.steps:
        current_index = len(clauses)
        if step.left >= current_index or step.right >= current_index:
            return False
        left = clauses[step.left]
        right = clauses[step.right]
        positive = step.pivot
        negative = -step.pivot
        if positive not in left or negative not in right:
            return False
        resolvent = _canonical_clause(
            tuple(literal for literal in left if literal != positive)
            + tuple(literal for literal in right if literal != negative)
        )
        clauses.append(resolvent)

    if proof.final_clause_index >= len(clauses):
        return False
    return clauses[proof.final_clause_index] == ()
