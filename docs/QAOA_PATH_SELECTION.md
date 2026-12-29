# QAOA Path-Selection Experiment

This module adds a gate-level Quantum Approximate Optimization Algorithm (QAOA)
experiment to the Indefinite Law research repository. It is an optional
simulation feature and does not change the SAT solver or claim quantum
advantage.

## Install and run

Install the optional quantum dependencies and development tools:

```bash
python -m pip install -e ".[dev,quantum]"
pytest
python examples/qaoa_path_selection.py
```

The implementation uses Qiskit circuit/statevector primitives and SciPy's
COBYLA optimizer. It does not require the legacy qiskit.algorithms.QAOA import.

## Binary encoding and QUBO

There is one qubit per candidate path, with computational-basis bit x_i=1
meaning path i is selected. The objective is

```
E(x) = sum_i c_i x_i + P (sum_i x_i - 1)^2
```

where c_i is the path cost and P>0 penalizes selecting zero or multiple
paths. The returned QUBO matrix Q is symmetric and uses x.T @ Q @ x, with
Q_ii=c_i-P and Q_ij=P for i!=j. This drops the constant P from the expanded penalty, so add P to x.T @ Q @ x to recover the stated objective exactly.

For the six supplied paths, the edge sums are:

| Variable | Candidate | Cost |
|---|---|---:|
| x0 | A-B-D-E-F-H | 5.5 |
| x1 | A-B-D-E-G-H | 5.9 |
| x2 | A-C-D-E-F-H | 5.6 |
| x3 | A-C-D-E-G-H | 6.0 |
| x4 | A-C-F-H | 3.9 |
| x5 | A-B-G-H | 3.7 |

Thus the classical one-hot optimum is x5 (A-B-G-H), with cost 3.7. This
baseline checks the QAOA output; finite-depth QAOA is not guaranteed to return
it on every run.

## Gate-level circuit

For n candidate paths, the circuit uses n qubits. The Ising form, up to its
constant term, is

```
H_C = sum_i h_i Z_i + sum_{i<j} J_ij Z_i Z_j
h_i = -(c_i-P)/2 - (n-1)P/2
J_ij = P/2
```

Each cost layer applies RZ(2 gamma h_i) to every qubit and
RZZ(2 gamma J_ij) to every pair. The standard X mixer applies RX(2 beta)
to each qubit. The initial state is prepared with Hadamards. For p=2:

```
H^n -> COST(gamma_1) -> MIXER(beta_1)
    -> COST(gamma_2) -> MIXER(beta_2) -> measurement
```

For six paths, each cost layer contains six RZ and fifteen RZZ gates; two
layers contain thirty RZZ interactions before hardware transpilation.

## API

- calculate_path_cost(path, edges): sum directed edge weights.
- path_selection_qubo(path_costs, penalty): build the one-hot QUBO matrix.
- build_qaoa_circuit(path_costs, gammas, betas, penalty, measure=False):
  construct the gate-level circuit for supplied numeric angles.
- solve_qaoa_paths(...): optimize angles with exact statevector expectation,
  then sample the resulting distribution.

The selected path is the highest-probability feasible one-hot state in the
statevector distribution. Counts contain sampled bitstrings in Qiskit display
order (highest qubit on the left).

## Research limits

This is a small dense QUBO with six qubits. Statevector simulation scales
exponentially in qubit count; the dense all-to-all penalty also requires
pairwise interactions. COBYLA is a local heuristic optimizer. A successful
optimizer status does not prove global optimality, and finite-shot samples may
omit the best state. Report seeds, depth, shots, optimizer settings,
feasible-state probability, and wall-clock cost in experiments.
