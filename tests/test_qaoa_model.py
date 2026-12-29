import pytest

pytest.importorskip("qiskit")

from indefinite_law.qaoa_model import (  # noqa: E402
    N_QUBITS,
    PATHS,
    QAOA_REPS,
    Z_COEFFS,
    ZZ_COEFF,
    best_one_hot_path,
    build_qaoa_circuit,
    decode_qiskit_bitstring,
    ising_energy,
)


def test_original_hamiltonian_coefficients_are_preserved():
    assert N_QUBITS == 6
    assert QAOA_REPS == 2
    assert Z_COEFFS == (-22.15, -22.40, -22.20, -22.45, -21.95, -21.85)
    assert ZZ_COEFF == 5.0
    assert len(PATHS) == 6


def test_exact_one_hot_minimum_is_path_six():
    index, path, _energy = best_one_hot_path()
    assert index == 5
    assert path == ("A", "B", "G", "H")


def test_qiskit_measurement_order_is_decoded_correctly():
    assert decode_qiskit_bitstring("100000") == (5, ("A", "B", "G", "H"))
    assert decode_qiskit_bitstring("000001") == (0, PATHS[0])
    assert decode_qiskit_bitstring("000000") == (-1, None)
    assert decode_qiskit_bitstring("000011") == (-1, None)


def test_cost_layer_gate_counts_match_complete_graph():
    circuit = build_qaoa_circuit([0.1, 0.2], [0.3, 0.4])
    operations = circuit.count_ops()
    assert circuit.num_qubits == 6
    assert operations["h"] == 6
    assert operations["rz"] == 12
    assert operations["rzz"] == 30  # 15 pair couplings x 2 layers
    assert operations["rx"] == 12


def test_ising_energy_accepts_logical_order_only():
    assert ising_energy("000001") == pytest.approx(
        ising_energy((0, 0, 0, 0, 0, 1))
    )
