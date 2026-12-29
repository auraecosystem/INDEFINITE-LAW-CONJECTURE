import pytest

from indefinite_law import (
    CNF,
    SATStatus,
    solve_adaptive,
    solve_dpll,
    verify_assignment,
    verify_unsat_proof,
)


def test_dimacs_parser_supports_multiline_clauses_and_round_trip():
    formula = CNF.from_dimacs(
        "c tiny example\np cnf 3 2\n1 -2\n3 0\n-1 0\n"
    )
    assert formula.num_variables == 3
    assert formula.clauses == ((1, -2, 3), (-1,))
    assert CNF.from_dimacs(formula.to_dimacs()) == formula


def test_dimacs_rejects_clause_count_mismatch_and_unterminated_clause():
    with pytest.raises(ValueError, match="declares"):
        CNF.from_dimacs("p cnf 1 2\n1 0\n")
    with pytest.raises(ValueError, match="terminating zero"):
        CNF.from_dimacs("p cnf 1 1\n1\n")


def test_sat_result_contains_assignment_verified_against_original_formula():
    formula = CNF(3, ((1, -2), (2, 3), (-1, 3)))
    result = solve_dpll(formula)
    assert result.status is SATStatus.SAT
    assert result.assignment is not None
    assert verify_assignment(formula, result.assignment)
    assert result.proof is None


def test_unsat_result_contains_checkable_exhaustive_dpll_proof():
    formula = CNF(2, ((1, 2), (1, -2), (-1, 2), (-1, -2)))
    result = solve_dpll(formula, variable_order="first")
    assert result.status is SATStatus.UNSAT
    assert result.assignment is None
    assert result.proof is not None
    assert verify_unsat_proof(formula, result.proof)


def test_unsat_proof_checker_rejects_tampering():
    formula = CNF(1, ((1,), (-1,)))
    result = solve_dpll(formula)
    assert result.status is SATStatus.UNSAT
    bad_proof = {"kind": "conflict", "clause": 0}
    assert not verify_unsat_proof(formula, bad_proof)


def test_empty_formula_is_sat_and_empty_clause_is_unsat():
    sat = solve_dpll(CNF(0, ()))
    unsat = solve_dpll(CNF(0, ((),)))
    assert sat.status is SATStatus.SAT
    assert sat.assignment == {}
    assert unsat.status is SATStatus.UNSAT
    assert verify_unsat_proof(CNF(0, ((),)), unsat.proof)


def test_node_budget_returns_unknown_not_unsat():
    formula = CNF(2, ((1, 2), (1, -2), (-1, 2), (-1, -2)))
    result = solve_dpll(formula, node_limit=1)
    assert result.status is SATStatus.UNKNOWN
    assert result.proof is None
    assert result.assignment is None


def test_adaptive_solver_returns_verified_sat_or_unsat_and_tracks_policy():
    sat_formula = CNF(3, ((1, 2), (-1, 3), (-2, 3)))
    sat_result = solve_adaptive(sat_formula, seed=17)
    assert sat_result.status is SATStatus.SAT
    assert verify_assignment(sat_formula, sat_result.assignment)
    assert sum(count for _, count in sat_result.stats.policy_choices) > 0

    unsat_formula = CNF(2, ((1, 2), (1, -2), (-1, 2), (-1, -2)))
    unsat_result = solve_adaptive(unsat_formula, seed=17)
    assert unsat_result.status is SATStatus.UNSAT
    assert verify_unsat_proof(unsat_formula, unsat_result.proof)


def test_adaptive_solver_is_reproducible_for_fixed_seed():
    formula = CNF(4, ((1, 2), (-1, 3), (-2, 4), (-3, -4)))
    first = solve_adaptive(formula, seed=123)
    second = solve_adaptive(formula, seed=123)
    assert first.status is second.status
    assert first.stats == second.stats


def test_invalid_formula_literals_are_rejected():
    with pytest.raises(ValueError, match="non-zero"):
        CNF(1, ((0,),))
    with pytest.raises(ValueError, match="exceeds"):
        CNF(1, ((2,),))
