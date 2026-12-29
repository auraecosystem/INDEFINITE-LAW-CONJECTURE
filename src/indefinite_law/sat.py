"""A small CNF/DPLL laboratory for testing adaptive Indefinite Law selection.

The UNSAT certificate is an exhaustive DPLL decision tree. Its size can be
exponential; this implementation makes no polynomial-time claim.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from random import Random
from typing import Callable, Mapping, Optional, Sequence

from .core import Action, IndefiniteLaw, ValidationResult, WorkState


@dataclass(frozen=True)
class CNF:
    """Conjunctive-normal-form formula using signed, one-based integer literals."""
    num_variables: int
    clauses: tuple[tuple[int, ...], ...]

    def __post_init__(self):
        if type(self.num_variables) is not int or self.num_variables < 0:
            raise ValueError("num_variables must be a non-negative integer")
        normalized = tuple(tuple(clause) for clause in self.clauses)
        for clause in normalized:
            for literal in clause:
                if type(literal) is not int or literal == 0:
                    raise ValueError("literals must be non-zero integers")
                if abs(literal) > self.num_variables:
                    raise ValueError(f"literal {literal} exceeds declared variable count")
        object.__setattr__(self, "clauses", normalized)

    @classmethod
    def from_dimacs(cls, text: str) -> "CNF":
        """Parse strict DIMACS CNF, allowing clauses to span multiple lines."""
        header = None
        tokens: list[str] = []
        for line_number, raw_line in enumerate(text.splitlines(), start=1):
            line = raw_line.strip()
            if not line or line.startswith("c"):
                continue
            if line.startswith("p"):
                if header is not None or tokens:
                    raise ValueError(f"unexpected DIMACS header on line {line_number}")
                parts = line.split()
                if len(parts) != 4 or parts[:2] != ["p", "cnf"]:
                    raise ValueError(f"invalid DIMACS header on line {line_number}")
                try:
                    header = (int(parts[2]), int(parts[3]))
                except ValueError as exc:
                    raise ValueError(f"invalid DIMACS counts on line {line_number}") from exc
                if header[0] < 0 or header[1] < 0:
                    raise ValueError("DIMACS counts cannot be negative")
                continue
            if header is None:
                raise ValueError(f"clause data before DIMACS header on line {line_number}")
            tokens.extend(line.split())

        if header is None:
            raise ValueError("missing DIMACS 'p cnf' header")
        clauses: list[tuple[int, ...]] = []
        current: list[int] = []
        for token in tokens:
            try:
                literal = int(token)
            except ValueError as exc:
                raise ValueError(f"invalid DIMACS literal: {token!r}") from exc
            if literal == 0:
                clauses.append(tuple(current))
                current = []
            else:
                current.append(literal)
        if current:
            raise ValueError("last DIMACS clause is missing its terminating zero")
        if len(clauses) != header[1]:
            raise ValueError(f"header declares {header[1]} clauses, parsed {len(clauses)}")
        return cls(header[0], tuple(clauses))

    @classmethod
    def from_file(cls, path: str | Path) -> "CNF":
        return cls.from_dimacs(Path(path).read_text(encoding="utf-8"))

    def to_dimacs(self) -> str:
        lines = [f"p cnf {self.num_variables} {len(self.clauses)}"]
        lines.extend(" ".join(map(str, clause)) + (" " if clause else "") + "0" for clause in self.clauses)
        return "\n".join(lines) + "\n"


class SATStatus(str, Enum):
    SAT = "SAT"
    UNSAT = "UNSAT"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class DPLLStats:
    nodes: int = 0
    decisions: int = 0
    propagations: int = 0
    conflicts: int = 0
    policy_choices: tuple[tuple[str, int], ...] = ()


@dataclass(frozen=True)
class SATResult:
    status: SATStatus
    assignment: Optional[dict[int, bool]]
    proof: Optional[dict[str, object]]
    stats: DPLLStats
    reason: str = ""


def verify_assignment(cnf: CNF, assignment: Mapping[int, bool]) -> bool:
    """Check a SAT witness against the original CNF, not a reduced formula."""
    for variable, value in assignment.items():
        if type(variable) is not int or not 1 <= variable <= cnf.num_variables:
            raise ValueError(f"assignment contains invalid variable: {variable!r}")
        if type(value) is not bool:
            raise ValueError(f"assignment for variable {variable} must be bool")
    for clause in cnf.clauses:
        if not any(
            abs(literal) in assignment and assignment[abs(literal)] == (literal > 0)
            for literal in clause
        ):
            return False
    return True


def _unit_propagate(
    cnf: CNF, initial: Mapping[int, bool]
) -> tuple[dict[int, bool], Optional[int], int]:
    """Solver-side deterministic unit propagation; returns conflict clause index."""
    assignment = dict(initial)
    propagations = 0
    while True:
        changed = False
        for clause_index, clause in enumerate(cnf.clauses):
            if any(
                abs(literal) in assignment
                and assignment[abs(literal)] == (literal > 0)
                for literal in clause
            ):
                continue
            unassigned = [literal for literal in clause if abs(literal) not in assignment]
            if not unassigned:
                return assignment, clause_index, propagations
            if len(unassigned) == 1:
                unit = unassigned[0]
                assignment[abs(unit)] = unit > 0
                propagations += 1
                changed = True
        if not changed:
            return assignment, None, propagations


def _is_satisfied(cnf: CNF, assignment: Mapping[int, bool]) -> bool:
    return all(
        any(
            abs(literal) in assignment
            and assignment[abs(literal)] == (literal > 0)
            for literal in clause
        )
        for clause in cnf.clauses
    )


def _unresolved(cnf: CNF, assignment: Mapping[int, bool]) -> list[tuple[int, ...]]:
    remaining = []
    for clause in cnf.clauses:
        if any(
            abs(literal) in assignment
            and assignment[abs(literal)] == (literal > 0)
            for literal in clause
        ):
            continue
        remaining.append(tuple(literal for literal in clause if abs(literal) not in assignment))
    return remaining


def _select_variable(
    cnf: CNF, assignment: Mapping[int, bool], strategy: str
) -> int:
    unresolved = _unresolved(cnf, assignment)
    occurrences = Counter(abs(literal) for clause in unresolved for literal in clause)
    if not occurrences:
        raise ValueError("no unassigned variable remains in an unresolved formula")

    if strategy == "first":
        return min(occurrences)
    if strategy == "max_occurrence":
        return max(occurrences, key=lambda variable: (occurrences[variable], -variable))
    if strategy == "shortest_clause":
        shortest = min(unresolved, key=lambda clause: (len(clause), tuple(abs(x) for x in clause)))
        return min(abs(literal) for literal in shortest)
    if strategy == "balanced_occurrence":
        positive = Counter(literal for clause in unresolved for literal in clause if literal > 0)
        negative = Counter(-literal for clause in unresolved for literal in clause if literal < 0)
        return max(
            occurrences,
            key=lambda variable: (
                min(positive[variable], negative[variable]),
                occurrences[variable],
                -variable,
            ),
        )
    raise ValueError(f"unknown variable-order strategy: {strategy}")


def _adaptive_candidates(cnf: CNF, assignment: Mapping[int, bool]):
    unresolved = _unresolved(cnf, assignment)
    occurrences = Counter(abs(literal) for clause in unresolved for literal in clause)
    if not occurrences:
        raise ValueError("no branch candidate exists")
    max_variable = max(occurrences, key=lambda variable: (occurrences[variable], -variable))
    shortest_clause = min(unresolved, key=lambda clause: (len(clause), tuple(abs(x) for x in clause)))
    shortest_variable = min(abs(literal) for literal in shortest_clause)
    positive = Counter(literal for clause in unresolved for literal in clause if literal > 0)
    negative = Counter(-literal for clause in unresolved for literal in clause if literal < 0)
    balanced_variable = max(
        occurrences,
        key=lambda variable: (
            min(positive[variable], negative[variable]),
            occurrences[variable],
            -variable,
        ),
    )
    total = max(1, sum(occurrences.values()))
    max_score = occurrences[max_variable] / total
    shortest_score = 1.0 / max(1, len(shortest_clause))
    balance_total = max(1, occurrences[balanced_variable])
    balanced_score = (2 * min(positive[balanced_variable], negative[balanced_variable]) + 1) / (balance_total + 1)
    return {
        "max_occurrence": (max_variable, max(max_score, 1e-12), 1.0),
        "shortest_clause": (shortest_variable, max(shortest_score, 1e-12), 1.0),
        "balanced_occurrence": (balanced_variable, max(balanced_score, 1e-12), 1.0),
    }


def _verify_unsat_node(
    cnf: CNF, initial: Mapping[int, bool], proof: object
) -> bool:
    """Proof checker with its own propagation loop, separate from the solver helper."""
    if not isinstance(proof, dict) or not isinstance(proof.get("kind"), str):
        return False
    assignment = dict(initial)

    # Independently recompute all forced unit assignments and the first conflict.
    while True:
        made_assignment = False
        conflict_index = None
        for index, clause in enumerate(cnf.clauses):
            clause_true = False
            open_literals = []
            for literal in clause:
                variable = abs(literal)
                if variable in assignment:
                    if assignment[variable] == (literal > 0):
                        clause_true = True
                        break
                else:
                    open_literals.append(literal)
            if clause_true:
                continue
            if len(open_literals) == 0:
                conflict_index = index
                break
            if len(open_literals) == 1:
                forced = open_literals[0]
                assignment[abs(forced)] = forced > 0
                made_assignment = True
        if conflict_index is not None:
            return proof.get("kind") == "conflict" and proof.get("clause") == conflict_index
        if not made_assignment:
            break

    all_satisfied = True
    for clause in cnf.clauses:
        if not any(
            variable in assignment and assignment[variable] == (literal > 0)
            for literal in clause
            for variable in (abs(literal),)
        ):
            all_satisfied = False
            break
    if all_satisfied or proof.get("kind") != "branch":
        return False

    variable = proof.get("variable")
    if type(variable) is not int or not 1 <= variable <= cnf.num_variables or variable in assignment:
        return False
    if not any(variable in (abs(literal) for literal in clause) for clause in cnf.clauses):
        return False
    false_child = proof.get("false")
    true_child = proof.get("true")
    if false_child is None or true_child is None:
        return False
    false_assignment = dict(assignment)
    false_assignment[variable] = False
    true_assignment = dict(assignment)
    true_assignment[variable] = True
    return (
        _verify_unsat_node(cnf, false_assignment, false_child)
        and _verify_unsat_node(cnf, true_assignment, true_child)
    )


def verify_unsat_proof(cnf: CNF, proof: object) -> bool:
    """Check a DPLL refutation tree. Proof size may be exponential in formula size."""
    return _verify_unsat_node(cnf, {}, proof)


def _solve(
    cnf: CNF,
    selector: Callable[[Mapping[int, bool]], int],
    *,
    node_limit: Optional[int],
    policy_counts: Optional[Counter] = None,
) -> SATResult:
    if node_limit is not None and (type(node_limit) is not int or node_limit < 1):
        raise ValueError("node_limit must be a positive integer or None")
    counters = Counter()
    policy_counts = policy_counts if policy_counts is not None else Counter()

    def search(incoming: Mapping[int, bool]):
        if node_limit is not None and counters["nodes"] >= node_limit:
            return SATStatus.UNKNOWN, None, None
        counters["nodes"] += 1
        assignment, conflict, propagated = _unit_propagate(cnf, incoming)
        counters["propagations"] += propagated
        if conflict is not None:
            counters["conflicts"] += 1
            return SATStatus.UNSAT, None, {"kind": "conflict", "clause": conflict}
        if _is_satisfied(cnf, assignment):
            witness = {variable: assignment.get(variable, False) for variable in range(1, cnf.num_variables + 1)}
            if not verify_assignment(cnf, witness):
                raise RuntimeError("internal SAT witness failed independent verification")
            return SATStatus.SAT, witness, None

        variable = selector(assignment)
        if variable in assignment or not 1 <= variable <= cnf.num_variables:
            raise RuntimeError("branch selector returned an invalid or assigned variable")
        counters["decisions"] += 1

        false_assignment = dict(assignment)
        false_assignment[variable] = False
        false_status, false_witness, false_proof = search(false_assignment)
        if false_status is SATStatus.SAT:
            return false_status, false_witness, None
        if false_status is SATStatus.UNKNOWN:
            return SATStatus.UNKNOWN, None, None

        true_assignment = dict(assignment)
        true_assignment[variable] = True
        true_status, true_witness, true_proof = search(true_assignment)
        if true_status is SATStatus.SAT:
            return true_status, true_witness, None
        if true_status is SATStatus.UNKNOWN:
            return SATStatus.UNKNOWN, None, None
        return SATStatus.UNSAT, None, {
            "kind": "branch",
            "variable": variable,
            "false": false_proof,
            "true": true_proof,
        }

    status, assignment, proof = search({})
    stats = DPLLStats(
        nodes=counters["nodes"],
        decisions=counters["decisions"],
        propagations=counters["propagations"],
        conflicts=counters["conflicts"],
        policy_choices=tuple(sorted(policy_counts.items())),
    )
    if status is SATStatus.UNSAT and not verify_unsat_proof(cnf, proof):
        raise RuntimeError("internal UNSAT proof failed independent verification")
    return SATResult(
        status=status,
        assignment=assignment,
        proof=proof if status is SATStatus.UNSAT else None,
        stats=stats,
        reason="node limit reached" if status is SATStatus.UNKNOWN else "",
    )


def solve_dpll(
    cnf: CNF,
    *,
    variable_order: str = "max_occurrence",
    node_limit: Optional[int] = None,
) -> SATResult:
    """Complete DPLL search until a result or optional node budget is reached."""
    valid = {"first", "max_occurrence", "shortest_clause", "balanced_occurrence"}
    if variable_order not in valid:
        raise ValueError(f"variable_order must be one of {sorted(valid)}")
    choices = Counter()

    def select(assignment: Mapping[int, bool]) -> int:
        choices[variable_order] += 1
        return _select_variable(cnf, assignment, variable_order)

    return _solve(
        cnf,
        select,
        node_limit=node_limit,
        policy_counts=choices,
    )


def solve_adaptive(
    cnf: CNF,
    *,
    seed: int = 0,
    temperature: float = 0.8,
    node_limit: Optional[int] = None,
) -> SATResult:
    """Use the IndefiniteLaw softmax policy to choose a branch heuristic per node.

    The policy chooses only which unassigned variable to branch on. DPLL still
    explores both truth values, so heuristic selection does not discard a branch.
    """
    rng = Random(seed)
    policy = IndefiniteLaw(
        lambda before, after, action: ValidationResult(True, True, "branch heuristic selected"),
        temperature=temperature,
        rng=rng,
    )
    choices = Counter()

    def select(assignment: Mapping[int, bool]) -> int:
        candidates = _adaptive_candidates(cnf, assignment)
        actions = [
            Action(
                name=name,
                apply=lambda state: state,
                estimated_information_gain=gain,
                estimated_cost=cost,
                description=f"choose variable {variable}",
            )
            for name, (variable, gain, cost) in candidates.items()
        ]
        selected = policy.choose(actions)
        choices[selected.name] += 1
        return candidates[selected.name][0]

    return _solve(cnf, select, node_limit=node_limit, policy_counts=choices)
