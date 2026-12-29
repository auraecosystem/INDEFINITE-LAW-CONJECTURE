"""Run the six-path QAOA example from the repository root."""
from __future__ import annotations

import json

from indefinite_law.qaoa import DEFAULT_PATHS, solve_qaoa_paths


def main():
    result = solve_qaoa_paths(reps=2, shots=4096, seed=7, maxiter=300)
    print("Candidate path costs:")
    for index, (path, cost) in enumerate(zip(DEFAULT_PATHS, result.path_costs)):
        print(f"  x{index}: {'-'.join(path)}  cost={cost:.3f}")
    print("\nOptimized QAOA parameters:")
    print(f"  gammas={result.gammas}")
    print(f"  betas={result.betas}")
    print(f"  expected penalized energy={result.expected_energy:.6f}")
    print(f"  probability of any one-hot feasible state={result.feasible_probability:.4%}")
    print("\nMost-probable feasible selection:")
    print(f"  bitstring={result.bitstring}")
    print(f"  path={'-'.join(result.selected_path)}")
    print(f"  path cost={result.selected_cost:.3f}")
    print(f"  optimizer success={result.optimizer_success}: {result.optimizer_message}")
    print("\nSampled measurement counts:")
    print(json.dumps(result.counts, indent=2))


if __name__ == "__main__":
    main()
