# Original Indefinite-Law QAOA Model

This repository includes a second, explicitly parameterized QAOA model for the
six candidate paths supplied for the Indefinite-Law experiment. It is separate
from the graph-derived path-cost demonstration in `indefinite_law.qaoa`.

## Logical encoding

Each logical qubit selects one candidate path:

| Qubit | Candidate path |
|---|---|
| q0 | A-B-D-E-F-H |
| q1 | A-B-D-E-G-H |
| q2 | A-C-D-E-F-H |
| q3 | A-C-D-E-G-H |
| q4 | A-C-F-H |
| q5 | A-B-G-H |

The feasible subspace is the six one-hot bitstrings. The intended lowest-energy
one-hot candidate is q5, path A-B-G-H. In logical q0..q5 order this is
`000001`; Qiskit's displayed measurement key reverses the register order and
is `100000`.

## Hamiltonian and gates

Ignoring the additive constant, the supplied Ising Hamiltonian is

```
H_C = sum_i h_i Z_i + 5 sum_(i<j) Z_i Z_j
h = [-22.15, -22.40, -22.20, -22.45, -21.95, -21.85]
```

There are six single-qubit Z terms and all 15 pairwise ZZ couplings. For each
cost layer the implementation applies:

- `RZ(2 * gamma * h[i])` to each qubit;
- `RZZ(10 * gamma)` to every pair of distinct qubits.

Each mixer layer applies `RX(2 * beta)` to all six qubits. The configured
circuit is:

```
H^⊗6
COST(gamma_1) -> MIXER(beta_1)
COST(gamma_2) -> MIXER(beta_2)
measure
```

The implementation checks the gate counts: 6 H, 12 RZ, 30 RZZ, and 12 RX
gates for p=2, before measurement.

## Run

Install the optional dependencies and run from the repository root:

```bash
python -m pip install -e '.[quantum]'
python examples/indefinite_law_qaoa_model.py
```

The optimizer minimizes the exact statevector expectation using SciPy COBYLA,
then samples the optimized probability distribution. It reports the optimized
angles, expected Hamiltonian energy, total one-hot probability, most-probable
feasible path, and sample counts.

COBYLA is a local classical optimizer. An optimizer success flag does not prove
global optimality, and this statevector simulation does not demonstrate quantum
advantage. The QAOA distribution can also assign probability to non-one-hot
states because the standard X mixer does not preserve the one-hot subspace;
the implementation reports that infeasibility rather than hiding it.
