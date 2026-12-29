"""A compact CDCL SAT solver with independently checked RUP proof traces."""
from __future__ import annotations
from collections import Counter
from dataclasses import dataclass
from typing import Mapping, Optional, Sequence
from .sat import CNF, SATStatus, verify_assignment

@dataclass(frozen=True)
class CDCLStats:
    decisions: int = 0
    propagations: int = 0
    conflicts: int = 0
    learned_clauses: int = 0
    backjumps: int = 0
    restarts: int = 0
    max_decision_level: int = 0

@dataclass(frozen=True)
class CDCLResult:
    status: SATStatus
    assignment: Optional[dict[int, bool]]
    proof: Optional[tuple[tuple[int, ...], ...]]
    stats: CDCLStats
    reason: str = ""

def _rup_conflict(clauses: Sequence[Sequence[int]], candidate: Sequence[int]) -> bool:
    """Negating candidate must cause unit propagation to conflict."""
    assignment: dict[int, bool] = {}
    def enqueue(literal: int) -> bool:
        variable, value = abs(literal), literal > 0
        previous = assignment.get(variable)
        if previous is not None:
            return previous == value
        assignment[variable] = value
        return True
    for literal in candidate:
        if not enqueue(-literal):
            return True
    while True:
        changed = False
        for clause in clauses:
            satisfied, open_literals = False, []
            for literal in clause:
                value = assignment.get(abs(literal))
                if value is not None and value == (literal > 0):
                    satisfied = True
                    break
                if value is None:
                    open_literals.append(literal)
            if satisfied:
                continue
            if not open_literals:
                return True
            if len(open_literals) == 1:
                if not enqueue(open_literals[0]):
                    return True
                changed = True
        if not changed:
            return False

def verify_rup_proof(cnf: CNF, proof: object, *, require_empty_clause: bool = True) -> bool:
    """Check deletion-free RUP additions; UNSAT traces end with the empty clause."""
    if not isinstance(proof, (tuple, list)) or not proof:
        return False
    working = [tuple(clause) for clause in cnf.clauses]
    for index, raw_clause in enumerate(proof):
        if not isinstance(raw_clause, (tuple, list)):
            return False
        clause = tuple(raw_clause)
        if any(type(lit) is not int or lit == 0 or abs(lit) > cnf.num_variables for lit in clause):
            return False
        if any(-lit in clause for lit in clause):
            return False
        if not _rup_conflict(working, clause):
            return False
        if not clause and index != len(proof) - 1:
            return False
        working.append(clause)
    return not require_empty_clause or tuple(proof[-1]) == ()

def _choose_branch(clauses: Sequence[Sequence[int]], assignment: Mapping[int, bool]) -> int:
    occurrences = Counter(
        abs(literal) for clause in clauses for literal in clause
        if abs(literal) not in assignment
        and not any(abs(other) in assignment and assignment[abs(other)] == (other > 0) for other in clause)
    )
    if not occurrences:
        raise RuntimeError("no branch variable in a non-satisfied formula")
    return max(occurrences, key=lambda variable: (occurrences[variable], -variable))

def solve_cdcl(
    cnf: CNF, *, node_limit: Optional[int] = None,
    restart_interval: Optional[int] = None, positive_phase: bool = True,
) -> CDCLResult:
    """Solve CNF using 1-UIP learning, non-chronological backjumping and optional geometric restarts.

    node_limit caps decisions. restart_interval is the initial conflict interval
    and doubles after each restart. Learned clauses survive restarts.
    """
    if node_limit is not None and (type(node_limit) is not int or node_limit < 1):
        raise ValueError("node_limit must be a positive integer or None")
    if restart_interval is not None and (type(restart_interval) is not int or restart_interval < 1):
        raise ValueError("restart_interval must be a positive integer or None")
    clauses = [list(clause) for clause in cnf.clauses]
    assignment: dict[int, bool] = {}
    levels: dict[int, int] = {}
    reasons: dict[int, Optional[int]] = {}
    trail: list[int] = []
    trail_limits: list[int] = []
    proof: list[tuple[int, ...]] = []
    decisions = propagations = conflicts = learned_count = backjumps = restarts = 0
    max_level = conflicts_since_restart = 0
    next_restart = restart_interval

    def decision_level() -> int:
        return len(trail_limits)

    def enqueue(literal: int, reason: Optional[int]) -> bool:
        variable, value = abs(literal), literal > 0
        previous = assignment.get(variable)
        if previous is not None:
            return previous == value
        assignment[variable] = value
        levels[variable] = decision_level()
        reasons[variable] = reason
        trail.append(literal)
        return True

    def propagate() -> Optional[int]:
        nonlocal propagations
        while True:
            changed = False
            for ci, clause in enumerate(clauses):
                satisfied, open_literals = False, []
                for literal in clause:
                    value = assignment.get(abs(literal))
                    if value is not None and value == (literal > 0):
                        satisfied = True
                        break
                    if value is None:
                        open_literals.append(literal)
                if satisfied:
                    continue
                if not open_literals:
                    return ci
                if len(open_literals) == 1:
                    if not enqueue(open_literals[0], ci):
                        return ci
                    propagations += 1
                    changed = True
            if not changed:
                return None

    def backtrack(target: int) -> None:
        nonlocal backjumps
        if target >= decision_level():
            return
        keep = trail_limits[target]
        for literal in trail[keep:]:
            variable = abs(literal)
            assignment.pop(variable, None)
            levels.pop(variable, None)
            reasons.pop(variable, None)
        del trail[keep:]
        del trail_limits[target:]
        backjumps += 1

    def analyze(conflict_index: int) -> tuple[list[int], int]:
        current = decision_level()
        learned = [0]
        seen: set[int] = set()
        path_count = 0
        trail_index = len(trail) - 1
        pivot = 0
        clause = clauses[conflict_index]
        while True:
            for literal in clause:
                variable = abs(literal)
                if variable == abs(pivot) or variable in seen:
                    continue
                level = levels.get(variable, 0)
                if level > 0:
                    seen.add(variable)
                    if level == current:
                        path_count += 1
                    else:
                        learned.append(literal)
            while trail_index >= 0 and abs(trail[trail_index]) not in seen:
                trail_index -= 1
            if trail_index < 0:
                raise RuntimeError("conflict analysis could not find a UIP")
            pivot = trail[trail_index]
            trail_index -= 1
            seen.remove(abs(pivot))
            path_count -= 1
            if path_count == 0:
                break
            reason_index = reasons.get(abs(pivot))
            if reason_index is None:
                raise RuntimeError("decision literal reached before first UIP")
            clause = clauses[reason_index]
        learned[0] = -pivot
        target = max((levels.get(abs(lit), 0) for lit in learned[1:]), default=0)
        return learned, target

    def finish(status, witness=None, trace=None, reason=""):
        stats = CDCLStats(decisions, propagations, conflicts, learned_count, backjumps, restarts, max_level)
        return CDCLResult(status, witness, trace, stats, reason)

    while True:
        conflict_index = propagate()
        if conflict_index is not None:
            conflicts += 1
            conflicts_since_restart += 1
            if decision_level() == 0:
                proof.append(())
                trace = tuple(proof)
                if not verify_rup_proof(cnf, trace):
                    raise RuntimeError("internal CDCL RUP proof failed independent verification")
                return finish(SATStatus.UNSAT, trace=trace)
            learned, target_level = analyze(conflict_index)
            learned_clause = tuple(learned)
            proof.append(learned_clause)
            clauses.append(list(learned_clause))
            learned_index = len(clauses) - 1
            learned_count += 1
            backtrack(target_level)
            if not enqueue(learned[0], learned_index):
                raise RuntimeError("asserting learned clause did not enqueue after backjump")
            if next_restart is not None and conflicts_since_restart >= next_restart:
                backtrack(0)
                restarts += 1
                conflicts_since_restart = 0
                next_restart *= 2
            continue

        if all(any(abs(lit) in assignment and assignment[abs(lit)] == (lit > 0) for lit in clause) for clause in cnf.clauses):
            witness = {v: assignment.get(v, False) for v in range(1, cnf.num_variables + 1)}
            if not verify_assignment(cnf, witness):
                raise RuntimeError("internal CDCL SAT witness failed verification")
            return finish(SATStatus.SAT, witness=witness)

        if node_limit is not None and decisions >= node_limit:
            return finish(SATStatus.UNKNOWN, reason="decision limit reached")
        variable = _choose_branch(cnf.clauses, assignment)
        trail_limits.append(len(trail))
        decisions += 1
        max_level = max(max_level, decision_level())
        if not enqueue(variable if positive_phase else -variable, None):
            raise RuntimeError("failed to enqueue a fresh decision literal")
