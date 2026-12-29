"""QAOA experiment for one-of-N candidate path selection.

Qiskit is optional. This circuit uses a standard X mixer and a penalized
one-hot QUBO. It is a small demonstrator, not a claim of quantum advantage.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping, Sequence

import numpy as np

try:
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
except ImportError as exc:
    raise ImportError(
        "QAOA support requires optional dependencies; install with "
        "python -m pip install -e '.[quantum]'."
    ) from exc


DEFAULT_EDGES: dict[str, float] = {
    "A-B": 1.0, "A-C": 1.3, "B-D": 1.1, "C-D": 0.9,
    "D-E": 1.2, "E-F": 1.0, "E-G": 1.5, "F-H": 1.2,
    "G-H": 1.1, "C-F": 1.4, "B-G": 1.6,
}
MAX_QAOA_CANDIDATES = 20  # Bounds 2**n statevector and energy-array memory.


DEFAULT_PATHS: tuple[tuple[str, ...], ...] = (
    ("A", "B", "D", "E", "F", "H"),
    ("A", "B", "D", "E", "G", "H"),
    ("A", "C", "D", "E", "F", "H"),
    ("A", "C", "D", "E", "G", "H"),
    ("A", "C", "F", "H"),
    ("A", "B", "G", "H"),
)


@dataclass(frozen=True)
class QAOAPathResult:
    """Optimization output; bit i selects candidate path i."""
    path_costs: tuple[float, ...]
    gammas: tuple[float, ...]
    betas: tuple[float, ...]
    probabilities: tuple[float, ...]
    counts: Mapping[str, int]
    selected_index: int
    selected_path: tuple[str, ...]
    selected_cost: float
    feasible_probability: float
    expected_energy: float
    optimizer_success: bool
    optimizer_message: str

    @property
    def bitstring(self) -> str:
        return format(self.selected_index, f"0{len(self.path_costs)}b")


def calculate_path_cost(path: Sequence[str], edges: Mapping[str, float]) -> float:
    """Return the sum of directed edge costs along a node sequence."""
    if len(path) < 2:
        raise ValueError("each path must contain at least two nodes")
    total = 0.0
    for left, right in zip(path, path[1:]):
        key = f"{left}-{right}"
        if key not in edges:
            raise ValueError(f"missing edge cost for {key}")
        value = float(edges[key])
        if not isfinite(value) or value < 0:
            raise ValueError(f"edge cost for {key} must be finite and non-negative")
        total += value
    return total


def path_selection_qubo(path_costs: Sequence[float], penalty: float = 10.0) -> np.ndarray:
    """Build Q so x.T @ Q @ x equals the penalized objective minus its constant P."""
    costs = np.asarray(path_costs, dtype=float)
    if costs.ndim != 1 or costs.size == 0 or not np.all(np.isfinite(costs)):
        raise ValueError("path_costs must be a non-empty finite one-dimensional sequence")
    if penalty <= 0 or not isfinite(penalty):
        raise ValueError("penalty must be finite and > 0")
    n = len(costs)
    qubo = np.zeros((n, n), dtype=float)
    for i, cost in enumerate(costs):
        qubo[i, i] = cost - penalty
        for j in range(i + 1, n):
            qubo[i, j] = qubo[j, i] = penalty
    return qubo


def _ising_coefficients(path_costs: Sequence[float], penalty: float):
    """Convert QUBO to E=constant+sum(h_i Z_i)+sum(J_ij Z_i Z_j)."""
    costs = np.asarray(path_costs, dtype=float)
    n = len(costs)
    coupling = penalty / 2.0
    fields = np.array([
        -(costs[i] - penalty) / 2.0 - (n - 1) * penalty / 2.0
        for i in range(n)
    ])
    constant = float(np.sum(costs - penalty) / 2.0 + n * (n - 1) * penalty / 4.0)
    return constant, fields, coupling


def build_qaoa_circuit(
    path_costs: Sequence[float],
    gammas: Sequence[float],
    betas: Sequence[float],
    penalty: float = 10.0,
    *,
    measure: bool = False,
) -> QuantumCircuit:
    """Build the gate-level p-layer QAOA circuit for the path-selection QUBO."""
    costs = np.asarray(path_costs, dtype=float)
    if costs.ndim != 1 or costs.size == 0 or not np.all(np.isfinite(costs)):
        raise ValueError("path_costs must be a non-empty finite sequence")
    if len(gammas) != len(betas) or len(gammas) == 0:
        raise ValueError("gammas and betas must have the same non-zero length")
    if not all(isfinite(float(v)) for v in (*gammas, *betas)):
        raise ValueError("QAOA angles must be finite")
    _, fields, coupling = _ising_coefficients(costs, penalty)
    n = len(costs)
    qc = QuantumCircuit(n, n if measure else 0)
    for q in range(n):
        qc.h(q)
    for gamma, beta in zip(gammas, betas):
        for q, field in enumerate(fields):
            qc.rz(2.0 * float(gamma) * field, q)
        for i in range(n):
            for j in range(i + 1, n):
                qc.rzz(2.0 * float(gamma) * coupling, i, j)
        for q in range(n):
            qc.rx(2.0 * float(beta), q)
    if measure:
        qc.measure(range(n), range(n))
    return qc


def solve_qaoa_paths(
    paths: Sequence[Sequence[str]] = DEFAULT_PATHS,
    edges: Mapping[str, float] = DEFAULT_EDGES,
    *,
    penalty: float = 10.0,
    reps: int = 2,
    shots: int = 4096,
    seed: int = 7,
    maxiter: int = 250,
) -> QAOAPathResult:
    """Optimize angles by exact statevector expectation, then sample the distribution.

    COBYLA is a local heuristic optimizer. A successful optimizer status does
    not prove global optimality; the selected path is the most-probable feasible
    one-hot state in the optimized statevector.
    """
    if reps < 1 or shots < 1 or maxiter < 1:
        raise ValueError("reps, shots, and maxiter must be positive")
    normalized_paths = tuple(tuple(path) for path in paths)
    if not normalized_paths:
        raise ValueError("at least one candidate path is required")
    costs = tuple(calculate_path_cost(path, edges) for path in normalized_paths)
    n = len(costs)
    if n > MAX_QAOA_CANDIDATES:
        raise ValueError(
            f"QAOA supports at most {MAX_QAOA_CANDIDATES} candidate paths; got {n}. "
            "Reduce the candidate set or use a classical optimizer for larger instances."
        )
    qubo = path_selection_qubo(costs, penalty)
    energies = np.empty(1 << n, dtype=float)
    for state in range(1 << n):
        bits = np.array([(state >> q) & 1 for q in range(n)], dtype=float)
        energies[state] = float(bits @ qubo @ bits)

    try:
        from scipy.optimize import minimize
    except ImportError as exc:
        raise ImportError("QAOA optimization requires SciPy; install the quantum extra.") from exc

    rng = np.random.default_rng(seed)
    initial = np.concatenate((rng.uniform(0.0, 2.0 * np.pi, reps),
                              rng.uniform(0.0, np.pi, reps)))

    def state_probabilities(parameters):
        circuit = build_qaoa_circuit(costs, parameters[:reps], parameters[reps:], penalty)
        return np.asarray(Statevector.from_instruction(circuit).probabilities(), dtype=float)

    def objective(parameters):
        return float(np.dot(state_probabilities(parameters), energies))

    optimization = minimize(
        objective, initial, method="COBYLA",
        options={"maxiter": maxiter, "rhobeg": 0.5, "tol": 1e-4},
    )
    probabilities = state_probabilities(optimization.x)
    feasible_states = [
        state for state in range(1 << n)
        if sum((state >> q) & 1 for q in range(n)) == 1
    ]
    selected = max(feasible_states, key=lambda state: probabilities[state])
    feasible_probability = float(sum(probabilities[state] for state in feasible_states))
    sampled = rng.choice(len(probabilities), size=shots, p=probabilities)
    counts: dict[str, int] = {}
    for state in sampled:
        key = format(int(state), f"0{n}b")
        counts[key] = counts.get(key, 0) + 1

    selected_path_index = selected.bit_length() - 1
    return QAOAPathResult(
        path_costs=costs,
        gammas=tuple(float(v) for v in optimization.x[:reps]),
        betas=tuple(float(v) for v in optimization.x[reps:]),
        probabilities=tuple(float(v) for v in probabilities),
        counts=dict(sorted(counts.items())),
        selected_index=selected,
        selected_path=normalized_paths[selected_path_index],
        selected_cost=costs[selected_path_index],
        feasible_probability=feasible_probability,
        expected_energy=float(np.dot(probabilities, energies)),
        optimizer_success=bool(optimization.success),
        optimizer_message=str(optimization.message),
    )


def enumerate_simple_paths(
    edges: Mapping[str, float],
    source: str,
    target: str,
    *,
    max_paths: int = MAX_QAOA_CANDIDATES,
) -> tuple[tuple[str, ...], ...]:
    """Enumerate directed, node-simple paths without Python recursion.

    Edge keys use the "FROM-TO" format. Results are deterministic (neighbors
    are visited lexicographically) and capped to avoid unbounded candidate
    growth on dense graphs. The cap truncates enumeration; it does not prove
    that the best path was included.
    """
    if not source or not target:
        raise ValueError("source and target must be non-empty node names")
    if source == target:
        raise ValueError("source and target must be different")
    if not isinstance(max_paths, int) or isinstance(max_paths, bool) or max_paths < 1:
        raise ValueError("max_paths must be a positive integer")

    adjacency: dict[str, list[str]] = {}
    for edge, raw_cost in edges.items():
        if not isinstance(edge, str) or "-" not in edge:
            raise ValueError(f"edge key {edge!r} must use the 'FROM-TO' format")
        left, right = edge.split("-", 1)
        if not left or not right or left == right:
            raise ValueError(f"invalid directed edge {edge!r}")
        cost = float(raw_cost)
        if not isfinite(cost) or cost < 0:
            raise ValueError(f"edge cost for {edge} must be finite and non-negative")
        adjacency.setdefault(left, []).append(right)

    for neighbors in adjacency.values():
        neighbors.sort()

    paths: list[tuple[str, ...]] = []
    route = [source]
    visited = {source}
    # Explicit iterator stack avoids RecursionError on long, sparse graphs.
    stack = [iter(adjacency.get(source, ()))]

    while stack and len(paths) < max_paths:
        try:
            neighbor = next(stack[-1])
        except StopIteration:
            stack.pop()
            if stack:
                visited.remove(route.pop())
            continue

        if neighbor in visited:
            continue

        route.append(neighbor)
        visited.add(neighbor)
        if neighbor == target:
            paths.append(tuple(route))
            visited.remove(route.pop())
        else:
            stack.append(iter(adjacency.get(neighbor, ())))

    return tuple(paths)


def solve_qaoa_graph(
    source: str,
    target: str,
    edges: Mapping[str, float],
    *,
    max_paths: int = MAX_QAOA_CANDIDATES,
    penalty: float = 10.0,
    reps: int = 2,
    shots: int = 4_096,
    seed: int = 7,
    maxiter: int = 250,
) -> QAOAPathResult:
    """Enumerate bounded simple paths, then optimize their one-hot selection.

    The statevector implementation supports at most MAX_QAOA_CANDIDATES
    candidates. Enumeration is iterative, so long routes do not consume the
    Python call stack. A truncated candidate set may omit the global optimum.
    """
    paths = enumerate_simple_paths(edges, source, target, max_paths=max_paths)
    if not paths:
        raise ValueError(f"no directed path found from {source!r} to {target!r}")
    if len(paths) > MAX_QAOA_CANDIDATES:
        raise ValueError(
            f"QAOA supports at most {MAX_QAOA_CANDIDATES} candidate paths; "
            f"enumeration produced {len(paths)}. Reduce max_paths or use a "
            "classical optimizer for larger instances."
        )
    return solve_qaoa_paths(
        paths,
        edges,
        penalty=penalty,
        reps=reps,
        shots=shots,
        seed=seed,
        maxiter=maxiter,
    )
