import pytest

pytest.importorskip("qiskit")

from indefinite_law.qaoa import (  # noqa: E402
    DEFAULT_EDGES, DEFAULT_PATHS, build_qaoa_circuit,
    calculate_path_cost, path_selection_qubo, solve_qaoa_paths,
)


def test_default_path_costs_match_graph():
    costs = [calculate_path_cost(path, DEFAULT_EDGES) for path in DEFAULT_PATHS]
    assert costs == pytest.approx([5.5, 5.9, 5.6, 6.0, 3.9, 3.7])


def test_qubo_encodes_exactly_one_path():
    q = path_selection_qubo([3.7, 3.9], penalty=10)
    assert q[0, 0] == pytest.approx(-6.3)
    assert q[0, 1] == q[1, 0] == 10
    assert q[1, 1] == pytest.approx(-6.1)
    values = [float(x @ q @ x) for x in ([1, 0], [0, 1], [0, 0], [1, 1])]
    assert values == pytest.approx([-6.3, -6.1, 0.0, 7.6])\n    # The omitted constant P restores the stated penalized objective.\n    assert [value + 10.0 for value in values] == pytest.approx([3.7, 3.9, 10.0, 17.6])


def test_gate_level_circuit_has_expected_gates():
    qc = build_qaoa_circuit([3.7, 3.9, 4.0], [0.1, 0.2], [0.3, 0.4])
    assert qc.num_qubits == 3
    assert qc.count_ops()["h"] == 3
    assert qc.count_ops()["rz"] == 6
    assert qc.count_ops()["rzz"] == 6
    assert qc.count_ops()["rx"] == 6


def test_qaoa_path_solver_returns_feasible_candidate():
    result = solve_qaoa_paths(reps=1, shots=256, seed=13, maxiter=100)
    assert result.selected_path in DEFAULT_PATHS
    assert result.selected_cost in result.path_costs
    assert 0.0 <= result.feasible_probability <= 1.0
    assert sum(result.counts.values()) == 256
    assert len(result.gammas) == len(result.betas) == 1
