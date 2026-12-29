"""The original six-qubit, p=2 Indefinite-Law QAOA Hamiltonian.

This model is kept explicit rather than silently deriving new coefficients from
the repository's separate graph-cost example. Qubit q_i selects candidate path
i; feasible solutions have Hamming weight one.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping

import numpy as np

try:
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
except ImportError as exc:  # pragma: no cover - depends on optional extra
    raise ImportError(
        "The Indefinite-Law QAOA model requires Qiskit. "
        "Install it with: python -m pip install -e '.[quantum]'"
    ) from exc


N_QUBITS = 6
QAOA_REPS = 2
Z_COEFFS: tuple[float, ...] = (-22.15, -22.40, -22.20, -22.45, -21.95, -21.85)
ZZ_COEFF = 5.0
PATHS: tuple[tuple[str, ...], ...] = (
    ("A", "B", "D", "E", "F", "H"),
    ("A", "B", "D", "E", "G", "H"),
    ("A", "C", "D", "E", "F", "H"),
    ("A", "C", "D", "E", "G", "H"),
    ("A", "C", "F", "H"),
    ("A", "B", "G", "H"),
)


@dataclass(frozen=True)
class IndefiniteLawQAOAResult:
    """Exact-statevector optimization and sampled output for the six-path model."""

    gammas: tuple[float, ...]
    betas: tuple[float, ...]
    probabilities: tuple[float, ...]
    counts: Mapping[str, int]
    expected_energy: float
    feasible_probability: float
    selected_index: int
    selected_path: tuple[str, ...]
    selected_energy: float
    optimizer_success: bool
    optimizer_message: str

    @property
    def logical_bitstring(self) -> str:
        """Bits in logical q0..q5 order."""
        return "".join(str((self.selected_index >> q) & 1) for q in range(N_QUBITS))

    @property
    def qiskit_bitstring(self) -> str:
        """Measurement-string order used by Qiskit (q5..q0)."""
        return self.logical_bitstring[::-1]


def ising_energy(bits: str | tuple[int, ...] | list[int]) -> float:
    """Evaluate sum(h_i Z_i) + 5 sum(i<j)(Z_i Z_j), omitting the constant."""
    if isinstance(bits, str):
        if len(bits) != N_QUBITS or any(bit not in "01" for bit in bits):
            raise ValueError("bits must be a six-character binary string in q0..q5 order")
        values = tuple(int(bit) for bit in bits)
    else:
        values = tuple(int(bit) for bit in bits)
        if len(values) != N_QUBITS or any(bit not in (0, 1) for bit in values):
            raise ValueError("bits must contain exactly six binary values")
    z = tuple(1 - 2 * bit for bit in values)
    single = sum(coef * zi for coef, zi in zip(Z_COEFFS, z))
    pair = ZZ_COEFF * sum(z[i] * z[j] for i in range(N_QUBITS) for j in range(i + 1, N_QUBITS))
    return float(single + pair)


def decode_qiskit_bitstring(bitstring: str) -> tuple[int, tuple[str, ...] | None]:
    """Decode a six-bit Qiskit count key into logical path index and path.

    Qiskit prints classical bits in reverse register order. For example, the
    logical state q5=1 is displayed as '100000', not '000001'.
    """
    raw = bitstring.replace(" ", "")
    if len(raw) != N_QUBITS or any(bit not in "01" for bit in raw):
        raise ValueError("expected a six-bit Qiskit measurement string")
    logical = raw[::-1]
    selected = [i for i, bit in enumerate(logical) if bit == "1"]
    if len(selected) != 1:
        return -1, None
    index = selected[0]
    return index, PATHS[index]


def build_qaoa_circuit(
    gammas: tuple[float, ...] | list[float],
    betas: tuple[float, ...] | list[float],
    *,
    measure: bool = False,
) -> QuantumCircuit:
    """Build H -> [cost(gamma_l) -> mixer(beta_l)] for the configured p layers."""
    if len(gammas) != QAOA_REPS or len(betas) != QAOA_REPS:
        raise ValueError(f"this model requires exactly p={QAOA_REPS} gamma and beta values")
    if not all(isfinite(float(value)) for value in (*gammas, *betas)):
        raise ValueError("all QAOA parameters must be finite")

    circuit = QuantumCircuit(N_QUBITS, N_QUBITS if measure else 0)
    circuit.h(range(N_QUBITS))
    for gamma, beta in zip(gammas, betas):
        for qubit, coefficient in enumerate(Z_COEFFS):
            circuit.rz(2.0 * float(gamma) * coefficient, qubit)
        for left in range(N_QUBITS):
            for right in range(left + 1, N_QUBITS):
                circuit.rzz(2.0 * float(gamma) * ZZ_COEFF, left, right)
        circuit.rx(2.0 * float(beta), range(N_QUBITS))
    if measure:
        circuit.measure(range(N_QUBITS), range(N_QUBITS))
    return circuit


def solve_indefinite_law_qaoa(
    *,
    shots: int = 4096,
    seed: int = 7,
    maxiter: int = 300,
) -> IndefiniteLawQAOAResult:
    """Optimize the fixed p=2 model using statevector expectation and COBYLA.

    COBYLA is a local classical optimizer; its success flag is not a proof of
    global optimality or quantum advantage. The Hamiltonian and circuit are
    exact for the coefficients declared above.
    """
    if shots < 1 or maxiter < 1:
        raise ValueError("shots and maxiter must be positive")
    try:
        from scipy.optimize import minimize
    except ImportError as exc:  # pragma: no cover - depends on optional extra
        raise ImportError("SciPy is required for angle optimization; install .[quantum].") from exc

    energies = np.empty(1 << N_QUBITS, dtype=float)
    for state in range(1 << N_QUBITS):
        logical_bits = tuple((state >> q) & 1 for q in range(N_QUBITS))
        energies[state] = ising_energy(logical_bits)

    rng = np.random.default_rng(seed)
    initial = np.concatenate((
        rng.uniform(0.0, 2.0 * np.pi, QAOA_REPS),
        rng.uniform(0.0, np.pi, QAOA_REPS),
    ))

    def probabilities(parameters: np.ndarray) -> np.ndarray:
        circuit = build_qaoa_circuit(parameters[:QAOA_REPS], parameters[QAOA_REPS:])
        return np.asarray(Statevector.from_instruction(circuit).probabilities(), dtype=float)

    def objective(parameters: np.ndarray) -> float:
        return float(np.dot(probabilities(parameters), energies))

    optimization = minimize(
        objective,
        initial,
        method="COBYLA",
        options={"maxiter": maxiter, "rhobeg": 0.5, "tol": 1e-5},
    )
    distribution = probabilities(optimization.x)
    feasible_states = [
        state for state in range(1 << N_QUBITS)
        if sum((state >> q) & 1 for q in range(N_QUBITS)) == 1
    ]
    selected_state = max(feasible_states, key=lambda state: distribution[state])
    selected_index = (selected_state & -selected_state).bit_length() - 1
    feasible_probability = float(sum(distribution[state] for state in feasible_states))

    sampled_states = rng.choice(len(distribution), size=shots, p=distribution)
    counts: dict[str, int] = {}
    for state in sampled_states:
        key = format(int(state), f"0{N_QUBITS}b")
        counts[key] = counts.get(key, 0) + 1

    logical_selected = tuple(
        (selected_state >> q) & 1 for q in range(N_QUBITS)
    )
    return IndefiniteLawQAOAResult(
        gammas=tuple(float(value) for value in optimization.x[:QAOA_REPS]),
        betas=tuple(float(value) for value in optimization.x[QAOA_REPS:]),
        probabilities=tuple(float(value) for value in distribution),
        counts=dict(sorted(counts.items())),
        expected_energy=float(np.dot(distribution, energies)),
        feasible_probability=feasible_probability,
        selected_index=selected_index,
        selected_path=PATHS[selected_index],
        selected_energy=ising_energy(logical_selected),
        optimizer_success=bool(optimization.success),
        optimizer_message=str(optimization.message),
    )


def best_one_hot_path() -> tuple[int, tuple[str, ...], float]:
    """Return the exact lowest-energy feasible one-hot state by enumeration."""
    candidates = []
    for index, path in enumerate(PATHS):
        bits = tuple(1 if q == index else 0 for q in range(N_QUBITS))
        candidates.append((ising_energy(bits), index, path))
    energy, index, path = min(candidates)
    return index, path, energy
