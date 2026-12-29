import random

import pytest

from indefinite_law import (
    CNF, SATStatus, export_drup_proof, parse_drup_proof, run_external_drat_trim,
    solve_cdcl, verify_assignment, verify_drup_text, verify_rup_proof, write_drup_proof,
)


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


def pigeonhole_formula(pigeons, holes):
    variables = lambda pigeon, hole: pigeon * holes + hole + 1
    clauses = []
    for pigeon in range(pigeons):
        clauses.append(tuple(variables(pigeon, hole) for hole in range(holes)))
        for left in range(holes):
            for right in range(left + 1, holes):
                clauses.append((-variables(pigeon, left), -variables(pigeon, right)))
    for hole in range(holes):
        for left in range(pigeons):
            for right in range(left + 1, pigeons):
                clauses.append((-variables(left, hole), -variables(right, hole)))
    return CNF(pigeons * holes, tuple(clauses))


def test_watched_literal_propagation_and_vsids_are_active():
    cnf = CNF(3, ((-1, -2, 3), (-1, -2, -3)))
    result = solve_cdcl(cnf)
    assert result.status is SATStatus.SAT
    assert result.stats.watched_literal_checks > 0
    assert result.stats.activity_bumps > 0


def test_learned_clause_reduction_preserves_unsat_proof():
    cnf = pigeonhole_formula(4, 3)
    result = solve_cdcl(cnf, restart_interval=8, reduce_interval=1)
    assert result.status is SATStatus.UNSAT
    assert result.stats.learned_clauses > 1
    assert result.stats.clause_deletions > 0
    assert verify_rup_proof(cnf, result.proof)


def test_drup_export_roundtrip_and_file_write(tmp_path):
    cnf = CNF(2, ((1, 2), (1, -2), (-1, 2), (-1, -2)))
    result = solve_cdcl(cnf)
    assert result.status is SATStatus.UNSAT
    text = export_drup_proof(result.proof)
    assert parse_drup_proof(text) == result.proof
    assert verify_drup_text(cnf, text)
    target = write_drup_proof(cnf, result.proof, tmp_path / "proof.drup")
    assert target.read_text(encoding="ascii") == text


def test_drup_parser_rejects_malformed_and_incomplete_traces():
    assert not verify_drup_text(CNF(1, ((1,),)), "1\n")
    assert not verify_drup_text(CNF(1, ((1,),)), "x 0\n")
    assert not verify_drup_text(CNF(1, ((1,),)), "1 0 0\n")


def test_external_checker_absence_is_not_reported_as_success(tmp_path):
    result = run_external_drat_trim(
        tmp_path / "formula.cnf", tmp_path / "proof.drup",
        executable="definitely-not-installed-drat-trim",
    )
    assert result["available"] is False
    assert result["verified"] is None


def test_cdcl_rejects_invalid_clause_reduction_interval():
    with pytest.raises(ValueError, match="reduce_interval"):
        solve_cdcl(CNF(0, ()), reduce_interval=0)


def test_cdcl_rejects_invalid_activity_decay():
    with pytest.raises(ValueError, match="activity_decay"):
        solve_cdcl(CNF(0, ()), activity_decay=1.0)


def test_cdcl_matches_independent_pysat_glucose_on_seeded_instances():
    pysat = pytest.importorskip("pysat.solvers")
    rng = random.Random(20301229)
    for _ in range(100):
        variable_count = rng.randint(1, 8)
        clauses = []
        for _ in range(rng.randint(0, 18)):
            width = rng.randint(1, min(5, variable_count))
            variables = rng.sample(range(1, variable_count + 1), width)
            clauses.append([
                variable if rng.choice((True, False)) else -variable
                for variable in variables
            ])
        cnf = CNF(variable_count, tuple(tuple(clause) for clause in clauses))
        with pysat.Solver(name="g3", bootstrap_with=clauses) as reference:
            expected_sat = reference.solve()
        result = solve_cdcl(cnf, restart_interval=rng.choice((None, 4, 8)))
        assert (result.status is SATStatus.SAT) is expected_sat
        if expected_sat:
            assert verify_assignment(cnf, result.assignment)
        else:
            assert verify_rup_proof(cnf, result.proof)


def test_cdcl_normalizes_duplicate_literals_without_changing_formula():
    cnf = CNF(2, ((1, 1), (-1, 2), (2, -2)))
    result = solve_cdcl(cnf)
    assert result.status is SATStatus.SAT
    assert verify_assignment(cnf, result.assignment)
