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

    clauses = [list(clause) for clause in cnf.clauses]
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