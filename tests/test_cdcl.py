import random

import pytest

from indefinite_law import CNF, SATStatus, solve_cdcl, verify_assignment, verify_rup_proof


def brute_force(cnf):
    for mask in range(1 << cnf.num_variables):
        assignment = {
            variable: bool(mask & (1 << (variable - 1)))
            for variable in range(1, cnf.num_variables + 1)
        }
        if verify_assignment(cnf, assignment):
            return assignment
    return None


def test_cdcl_sat_witness_is_checked_against_original_formula():
    cnf = CNF(4, ((1, 2), (-1, 3), (-2, 4), (-3, -4)))
    result = solve_cdcl(cnf)
    assert result.status is SATStatus.SAT
    assert result.assignment is not None
    assert verify_assignment(cnf, result.assignment)
    assert result.proof is None



def test_cdcl_performs_non_chronological_backjumping():
    # x1 is decided first; x2 then forces contradictory values for x3.
    # The learned clause depends on x1 and x2, so the solver backjumps from
    # decision level 2 to level 1 rather than undoing only the latest assignment.
    cnf = CNF(3, ((-1, -2, 3), (-1, -2, -3)))
    result = solve_cdcl(cnf)
    assert result.status is SATStatus.SAT
    assert verify_assignment(cnf, result.assignment)
    assert result.stats.max_decision_level == 2
    assert result.stats.backjumps >= 1
    assert result.stats.learned_clauses >= 1


def test_cdcl_unsat_returns_rup_trace_with_final_empty_clause():
    cnf = CNF(2, ((1, 2), (1, -2), (-1, 2), (-1, -2)))
    result = solve_cdcl(cnf)
    assert result.status is SATStatus.UNSAT
    assert result.assignment is None
    assert result.proof is not None
    assert result.proof[-1] == ()
    assert verify_rup_proof(cnf, result.proof)


def test_rup_checker_rejects_tampered_or_non_rup_steps():
    cnf = CNF(1, ((1,),))
    assert not verify_rup_proof(cnf, ((-1,), ()))
    assert not verify_rup_proof(cnf, ((1,),))
    assert not verify_rup_proof(cnf, ((1, -1), ()))
    assert not verify_rup_proof(cnf, ((0,), ()))


def test_cdcl_root_conflict_produces_empty_clause_proof():
    cnf = CNF(1, ((1,), (-1,)))
    result = solve_cdcl(cnf)
    assert result.status is SATStatus.UNSAT
    assert result.proof == ((),)
    assert verify_rup_proof(cnf, result.proof)


def test_cdcl_decision_limit_returns_unknown_not_unsat():
    cnf = CNF(3, ((1, 2, 3),))
    result = solve_cdcl(cnf, node_limit=1, positive_phase=False)
    assert result.status is SATStatus.UNKNOWN
    assert result.proof is None


def test_cdcl_restart_policy_retains_validity_and_counts_restarts():
    cnf = CNF(2, ((1, 2), (1, -2), (-1, 2), (-1, -2)))
    result = solve_cdcl(cnf, restart_interval=1)
    assert result.status is SATStatus.UNSAT
    assert result.stats.restarts >= 1
    assert verify_rup_proof(cnf, result.proof)


def test_cdcl_matches_brute_force_on_seeded_small_formulas():
    rng = random.Random(20261229)
    for _ in range(120):
        variable_count = rng.randint(1, 5)
        clauses = []
        for _ in range(rng.randint(0, 10)):
            width = rng.randint(1, min(4, variable_count))
            variables = rng.sample(range(1, variable_count + 1), width)
            clauses.append(tuple(v if rng.choice((True, False)) else -v for v in variables))
        cnf = CNF(variable_count, tuple(clauses))
        expected = brute_force(cnf)
        result = solve_cdcl(cnf, restart_interval=rng.choice((None, 1, 2, 4)))
        if expected is None:
            assert result.status is SATStatus.UNSAT
            assert verify_rup_proof(cnf, result.proof)
        else:
            assert result.status is SATStatus.SAT
            assert verify_assignment(cnf, result.assignment)


def test_restart_interval_must_be_positive():
    with pytest.raises(ValueError, match="restart_interval"):
        solve_cdcl(CNF(0, ()), restart_interval=0)
