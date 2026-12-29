import pytest

pytest.importorskip("qiskit")

from indefinite_law.qaoa import (  # noqa: E402
    DEFAULT_EDGES, DEFAULT_PATHS, build_qaoa_circuit,
    calculate_path_cost, enumerate_simple_paths, path_selection_qubo,
    solve_qaoa_graph, solve_qaoa_paths,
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
    assert values == pytest.approx([-6.3, -6.1, 0.0, 7.6])
    assert [value + 10.0 for value in values] == pytest.approx([3.7, 3.9, 10.0, 17.6])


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


def test_enumerate_simple_paths_is_deterministic_and_node_simple():
    edges = {"A-B": 1.0, "A-C": 2.0, "B-C": 0.5, "B-D": 2.0, "C-D": 1.0, "C-A": 1.0}
    assert enumerate_simple_paths(edges, "A", "D") == (
        ("A", "B", "C", "D"),
        ("A", "B", "D"),
        ("A", "C", "D"),
    )


def test_path_enumeration_honors_cap_and_rejects_bad_inputs():
    edges = {"A-B": 1.0, "A-C": 1.0, "B-D": 1.0, "C-D": 1.0}
    assert len(enumerate_simple_paths(edges, "A", "D", max_paths=1)) == 1
    with pytest.raises(ValueError, match="no directed path"):
        solve_qaoa_graph("D", "A", edges, reps=1, shots=32, maxiter=5)
    with pytest.raises(ValueError, match="max_paths"):
        enumerate_simple_paths(edges, "A", "D", max_paths=0)


def test_qaoa_graph_solver_uses_enumerated_candidates():
    edges = {"A-B": 1.0, "A-C": 2.0, "B-D": 2.0, "C-D": 1.0}
    result = solve_qaoa_graph("A", "D", edges, reps=1, shots=64, seed=5, maxiter=20)
    assert result.selected_path in (("A", "B", "D"), ("A", "C", "D"))
    assert result.path_costs == pytest.approx((3.0, 3.0))



def test_path_enumeration_handles_routes_beyond_python_recursion_limit():
    edges = {f"N{i}-N{i + 1}": 1.0 for i in range(1_500)}
    path = enumerate_simple_paths(edges, "N0", "N1500")
    assert len(path) == 1
    assert len(path[0]) == 1_501


def test_qaoa_solver_rejects_candidate_count_before_statevector_allocation():
    paths = tuple(("A", "B") for _ in range(21))
    with pytest.raises(ValueError, match="at most 20 candidate paths"):
        solve_qaoa_paths(paths, {"A-B": 1.0})
