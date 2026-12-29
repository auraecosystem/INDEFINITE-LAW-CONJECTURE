# QAOA path-selection experiment

The optional QAOA module models selection among candidate routes as a one-hot
binary optimization problem. It is intended for small experiments and does not
claim quantum advantage.

## Fixed candidate paths

Run the original six-route demonstration with:

    python -m pip install -e ".[quantum]"
    python examples/qaoa_path_selection.py

Each binary variable selects one candidate path. For path costs c_i and
selection bits x_i, the penalized objective is:

    E(x) = sum_i(c_i * x_i) + P(1 - sum_i(x_i))^2 - P

The QUBO matrix is constructed so that x.T @ Q @ x equals E(x). The constant
P is omitted from the matrix because it does not affect the minimizing
bitstring. Choose P large enough to make non-one-hot states unattractive.

## Generate candidates from a directed graph

Edges use the existing "FROM-TO" string format and non-negative finite
weights. The enumerate_simple_paths function enumerates node-simple directed
paths in deterministic lexical order, with a hard max_paths cap. Traversal is
iterative, so long routes do not depend on Python recursion depth:

    from indefinite_law.qaoa import enumerate_simple_paths, solve_qaoa_graph

    edges = {
        "A-B": 1.0,
        "A-C": 1.3,
        "B-D": 1.1,
        "C-D": 0.9,
    }
    paths = enumerate_simple_paths(edges, "A", "D", max_paths=20)
    result = solve_qaoa_graph(
        "A", "D", edges,
        max_paths=20,
        reps=2,
        shots=2048,
        seed=7,
    )
    print(paths)
    print(result.selected_path, result.selected_cost)

The statevector solver accepts at most 20 candidate paths to bound its exponential memory use. The default max_paths is 20; callers may request a larger enumeration cap, but solve_qaoa_graph rejects results above the 20-candidate solver limit before allocating a statevector. The graph solver optimizes only over enumerated candidates. If the path cap is
reached, the candidate set may be incomplete; the selected path is not
necessarily the globally shortest route in the full graph. For exact shortest
paths, compare against a classical shortest-path algorithm.

## Reproducibility and limits

- The optional quantum extra installs NumPy, SciPy and Qiskit.
- The implementation uses a statevector simulator and a classical COBYLA
  optimizer for QAOA angles; it is not a hardware execution backend.
- Sampling is simulated from the optimized statevector.
- The most-probable feasible state is returned, not a proof of global
  optimality.
- QAOA is stochastic/heuristic; compare repeated seeds and a classical
  baseline before interpreting results.
- Candidate enumeration can grow exponentially; use max_paths deliberately.
