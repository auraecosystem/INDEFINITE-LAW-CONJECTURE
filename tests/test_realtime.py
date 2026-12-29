import pytest

from indefinite_law.science.realtime import dispatch


def test_realtime_math_dispatch_returns_result():
    response = dispatch({"type": "math", "expression": "sqrt(16)"})
    assert response["type"] == "math"
    assert response["result"] == 4.0


def test_realtime_quantum_dispatch_returns_statevector():
    response = dispatch({
        "type": "quantum",
        "num_qubits": 2,
        "gates": [{"name": "H", "qubit": 0}, {"name": "CNOT", "control": 0, "target": 1}],
    })
    assert response["result"]["probabilities"] == pytest.approx([0.5, 0.0, 0.0, 0.5])


@pytest.mark.parametrize("solver", ["dpll", "adaptive", "cdcl"])
def test_realtime_sat_dispatch_verifies_sat_witness(solver):
    response = dispatch({
        "type": "sat", "solver": solver, "seed": 11, "node_limit": 100,
        "dimacs": "p cnf 2 2\n1 0\n-1 2 0\n",
    })
    assert response["result"]["status"] == "SAT"
    assert response["result"]["certificate_verified"] is True
    assert response["result"]["assignment"]


@pytest.mark.parametrize("solver", ["dpll", "adaptive", "cdcl"])
def test_realtime_sat_dispatch_verifies_unsat_certificate(solver):
    response = dispatch({
        "type": "sat", "solver": solver, "seed": 11, "node_limit": 100,
        "dimacs": "p cnf 1 2\n1 0\n-1 0\n",
    })
    assert response["result"]["status"] == "UNSAT"
    assert response["result"]["certificate_verified"] is True
    assert response["result"]["proof"]


def test_realtime_sat_node_limit_is_unknown_not_unsat():
    response = dispatch({
        "type": "sat", "solver": "dpll", "node_limit": 1,
        "dimacs": "p cnf 2 2\n1 2 0\n-1 -2 0\n",
    })
    assert response["result"]["status"] == "UNKNOWN"
    assert response["result"]["certificate_verified"] is False


def test_realtime_sat_rejects_unknown_solver():
    with pytest.raises(ValueError, match="solver must be"):
        dispatch({"type": "sat", "solver": "guess", "dimacs": "p cnf 0 0\n"})
