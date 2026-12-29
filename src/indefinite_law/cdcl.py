"""Scalable experimental CDCL solver with watched literals and RUP proofs."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import shutil
import subprocess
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
    watched_literal_checks: int = 0
    clause_deletions: int = 0
    max_active_clauses: int = 0
    activity_bumps: int = 0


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


def export_drup_proof(proof: Sequence[Sequence[int]]) -> str:
    """Serialize a deletion-free DRUP/RUP trace (one zero-terminated clause per line)."""
    if not isinstance(proof, (tuple, list)) or not proof:
        raise ValueError("proof must contain at least one clause")
    lines = []
    for raw_clause in proof:
        clause = tuple(raw_clause)
        if any(type(lit) is not int or lit == 0 for lit in clause):
            raise ValueError("proof literals must be non-zero integers")
        if len(set(clause)) != len(clause) or any(-lit in clause for lit in clause):
            raise ValueError("proof clauses must not contain duplicate or complementary literals")
        lines.append(" ".join(map(str, clause)) + (" " if clause else "") + "0")
    if tuple(proof[-1]) != ():
        raise ValueError("UNSAT DRUP trace must end with the empty clause")
    return "\n".join(lines) + "\n"



def parse_drup_proof(text: str) -> tuple[tuple[int, ...], ...]:
    """Parse a strict zero-terminated DRUP text trace."""
    clauses = []
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("c"):
            continue
        try:
            values = [int(token) for token in line.split()]
        except ValueError as exc:
            raise ValueError(f"non-integer DRUP token on line {line_number}") from exc
        if not values or values[-1] != 0 or 0 in values[:-1]:
            raise ValueError(f"DRUP line {line_number} must end with exactly one zero")
        clause = tuple(values[:-1])
        if len(set(clause)) != len(clause) or any(-lit in clause for lit in clause):
            raise ValueError(f"duplicate or complementary literal on DRUP line {line_number}")
        clauses.append(clause)
    if not clauses or clauses[-1] != ():
        raise ValueError("DRUP trace must end with an empty clause")
    return tuple(clauses)


def verify_drup_text(cnf: CNF, text: str) -> bool:
    """Parse and independently verify a DRUP text trace."""
    try:
        return verify_rup_proof(cnf, parse_drup_proof(text))
    except (TypeError, ValueError):
        return False


def write_drup_proof(cnf: CNF, proof: Sequence[Sequence[int]], path: str | Path) -> Path:
    """Write a locally verified DRUP trace suitable for an external proof checker."""
    if not verify_rup_proof(cnf, proof):
        raise ValueError("refusing to export an invalid RUP proof")
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(export_drup_proof(proof), encoding="ascii")
    return target


def run_external_drat_trim(cnf_path: str | Path, proof_path: str | Path, *,
                           executable: str = "drat-trim", timeout: float = 60.0) -> dict:
    """Run drat-trim if installed; never silently treat an unavailable checker as success."""
    binary = shutil.which(executable) if "/" not in executable else executable
    if not binary or not Path(binary).is_file():
        return {"available": False, "verified": None, "checker": executable,
                "message": "External checker executable was not found."}
    try:
        completed = subprocess.run(
            [binary, str(cnf_path), str(proof_path)],
            capture_output=True, text=True, timeout=timeout, check=False,
        )
    except subprocess.TimeoutExpired:
        return {"available": True, "verified": None, "checker": str(binary),
                "message": f"External proof check exceeded {timeout} seconds."}
    return {
        "available": True, "verified": completed.returncode == 0,
        "checker": str(binary), "returncode": completed.returncode,
        "stdout": completed.stdout[-4000:], "stderr": completed.stderr[-4000:],
    }


def _choose_branch(clauses: Sequence[Sequence[int]], active: Sequence[bool],
                   assignment: Mapping[int, bool], activity: Sequence[float]) -> int:
    occurrences = Counter()
    for index, clause in enumerate(clauses):
        if not active[index]:
            continue
        if any(abs(lit) in assignment and assignment[abs(lit)] == (lit > 0) for lit in clause):
            continue
        for literal in clause:
            if abs(literal) not in assignment:
                occurrences[abs(literal)] += 1
    if not occurrences:
        raise RuntimeError("no branch variable in a non-satisfied formula")
    return max(occurrences, key=lambda variable: (activity[variable], occurrences[variable], -variable))


def solve_cdcl(
    cnf: CNF, *, node_limit: Optional[int] = None,
    restart_interval: Optional[int] = None, positive_phase: bool = True,
    reduce_interval: Optional[int] = None, activity_decay: float = 0.95,
) -> CDCLResult:
    """Solve CNF using watched literals, VSIDS-style activity, 1-UIP and restarts.

    node_limit caps decisions. restart_interval is the initial conflict interval
    and doubles after each restart. reduce_interval triggers learned-clause
    database reduction after that many learned clauses. Locked reason clauses
    are never deleted. Learned proof steps are retained in the RUP trace even
    when the search database later deletes a clause.
    """
    if node_limit is not None and (type(node_limit) is not int or node_limit < 1):
        raise ValueError("node_limit must be a positive integer or None")
    if restart_interval is not None and (type(restart_interval) is not int or restart_interval < 1):
        raise ValueError("restart_interval must be a positive integer or None")
    if reduce_interval is not None and (type(reduce_interval) is not int or reduce_interval < 1):
        raise ValueError("reduce_interval must be a positive integer or None")
    if not isinstance(activity_decay, (int, float)) or not 0.0 < activity_decay < 1.0:
        raise ValueError("activity_decay must be between 0 and 1")

    # Normalize repeated literals so a set-backed watch list never has the same
    # clause registered twice under one watched literal. Tautologies remain valid.
    clauses = [list(dict.fromkeys(clause)) for clause in cnf.clauses]
    original_count = len(clauses)
    active = [True] * len(clauses)
    watches: list[list[int]] = []
    watch_lists: dict[int, set[int]] = {}
    clause_lbd: list[int] = [0] * len(clauses)
    assignment: dict[int, bool] = {}
    levels: dict[int, int] = {}
    reasons: dict[int, Optional[int]] = {}
    trail: list[int] = []
    trail_limits: list[int] = []
    qhead = 0
    saved_phase: dict[int, bool] = {}
    activity = [0.0] * (cnf.num_variables + 1)
    activity_increment = 1.0
    proof: list[tuple[int, ...]] = []
    decisions = propagations = conflicts = learned_count = backjumps = restarts = 0
    watched_checks = deletions = bumps = 0
    max_level = conflicts_since_restart = 0
    max_active = len(clauses)
    next_restart = restart_interval
    root_conflict = False

    def decision_level() -> int:
        return len(trail_limits)

    def watch_add(literal: int, clause_index: int) -> None:
        watch_lists.setdefault(literal, set()).add(clause_index)

    def watch_remove(literal: int, clause_index: int) -> None:
        entries = watch_lists.get(literal)
        if entries is not None:
            entries.discard(clause_index)
            if not entries:
                watch_lists.pop(literal, None)

    def add_clause(clause: Sequence[int]) -> int:
        index = len(clauses)
        item = list(clause)
        clauses.append(item)
        active.append(True)
        clause_lbd.append(len({levels.get(abs(lit), 0) for lit in item}))
        if len(item) >= 2:
            watches.append([0, 1])
            watch_add(item[0], index)
            watch_add(item[1], index)
        else:
            watches.append([-1, -1])
        return index

    # Original clauses establish the initial two watched literals.
    for index, clause in enumerate(clauses):
        if len(clause) >= 2:
            watches.append([0, 1])
            watch_add(clause[0], index)
            watch_add(clause[1], index)
        else:
            watches.append([-1, -1])
            if not clause:
                root_conflict = True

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

    # Enqueue all original unit clauses at level zero.
    for index, clause in enumerate(clauses):
        if len(clause) == 1 and not enqueue(clause[0], index):
            root_conflict = True

    def propagate() -> Optional[int]:
        nonlocal qhead, propagations, watched_checks
        while qhead < len(trail):
            assigned_literal = trail[qhead]
            qhead += 1
            false_literal = -assigned_literal
            pending = list(watch_lists.get(false_literal, ()))
            for clause_index in pending:
                watched_checks += 1
                if not active[clause_index]:
                    watch_remove(false_literal, clause_index)
                    continue
                clause = clauses[clause_index]
                positions = watches[clause_index]
                if clause[positions[0]] == false_literal:
                    false_slot, other_slot = 0, 1
                elif clause[positions[1]] == false_literal:
                    false_slot, other_slot = 1, 0
                else:
                    watch_remove(false_literal, clause_index)
                    continue
                other_literal = clause[positions[other_slot]]
                other_value = assignment.get(abs(other_literal))
                if other_value is not None and other_value == (other_literal > 0):
                    continue
                replacement = None
                for position, literal in enumerate(clause):
                    if position == positions[other_slot] or position == positions[false_slot]:
                        continue
                    value = assignment.get(abs(literal))
                    if value is None or value == (literal > 0):
                        replacement = position
                        break
                if replacement is not None:
                    positions[false_slot] = replacement
                    watch_remove(false_literal, clause_index)
                    watch_add(clause[replacement], clause_index)
                    continue
                if other_value is not None:
                    return clause_index
                if not enqueue(other_literal, clause_index):
                    return clause_index
                propagations += 1
        return None

    def backtrack(target: int) -> None:
        nonlocal backjumps, qhead
        if target >= decision_level():
            return
        keep = trail_limits[target]
        for literal in trail[keep:]:
            variable = abs(literal)
            saved_phase[variable] = assignment[variable]
            assignment.pop(variable, None)
            levels.pop(variable, None)
            reasons.pop(variable, None)
        del trail[keep:]
        del trail_limits[target:]
        qhead = min(qhead, len(trail))
        backjumps += 1

    def analyze(conflict_index: int) -> tuple[list[int], int]:
        nonlocal activity_increment, bumps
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
                    activity[variable] += activity_increment
                    bumps += 1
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
        activity_increment /= activity_decay
        if activity_increment > 1e100:
            scale = max(activity)
            if scale:
                for variable in range(1, len(activity)):
                    activity[variable] /= scale
                activity_increment /= scale
        return learned, target

    def reduce_database() -> None:
        nonlocal deletions
        locked = {reason for reason in reasons.values() if reason is not None}
        candidates = [
            index for index in range(original_count, len(clauses))
            if active[index] and index not in locked and len(clauses[index]) >= 2
        ]
        if len(candidates) < 2:
            return
        candidates.sort(key=lambda index: (clause_lbd[index], len(clauses[index]), index))
        for index in candidates[len(candidates) // 2:]:
            for literal in (clauses[index][watches[index][0]], clauses[index][watches[index][1]]):
                watch_remove(literal, index)
            active[index] = False
            deletions += 1

    def finish(status, witness=None, trace=None, reason=""):
        stats = CDCLStats(
            decisions, propagations, conflicts, learned_count, backjumps, restarts,
            max_level, watched_checks, deletions, max_active, bumps,
        )
        return CDCLResult(status, witness, trace, stats, reason)

    if root_conflict:
        proof.append(())
        trace = tuple(proof)
        if not verify_rup_proof(cnf, trace):
            raise RuntimeError("internal CDCL root proof failed verification")
        return finish(SATStatus.UNSAT, trace=trace)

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
            learned_index = add_clause(learned_clause)
            learned_count += 1
            backtrack(target_level)
            if not enqueue(learned[0], learned_index):
                raise RuntimeError("asserting learned clause did not enqueue after backjump")
            max_active = max(max_active, sum(active))
            if reduce_interval is not None and learned_count % reduce_interval == 0:
                reduce_database()
            if next_restart is not None and conflicts_since_restart >= next_restart:
                backtrack(0)
                restarts += 1
                conflicts_since_restart = 0
                next_restart *= 2
            continue

        if all(any(abs(lit) in assignment and assignment[abs(lit)] == (lit > 0) for lit in clause)
               for clause in cnf.clauses):
            witness = {v: assignment.get(v, False) for v in range(1, cnf.num_variables + 1)}
            if not verify_assignment(cnf, witness):
                raise RuntimeError("internal CDCL SAT witness failed verification")
            return finish(SATStatus.SAT, witness=witness)

        if node_limit is not None and decisions >= node_limit:
            return finish(SATStatus.UNKNOWN, reason="decision limit reached")
        variable = _choose_branch(clauses, active, assignment, activity)
        trail_limits.append(len(trail))
        decisions += 1
        max_level = max(max_level, decision_level())
        preferred = saved_phase.get(variable, positive_phase)
        if not enqueue(variable if preferred else -variable, None):
            raise RuntimeError("failed to enqueue a fresh decision literal")
