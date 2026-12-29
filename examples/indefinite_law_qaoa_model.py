"""Run the repository's original six-qubit, p=2 Indefinite-Law QAOA model."""
from __future__ import annotations

import json

from indefinite_law.qaoa_model import (
    PATHS,
    best_one_hot_path,
    build_qaoa_circuit,
    solve_indefinite_law_qaoa,
)


def main() -> None:
    exact_index, exact_path, exact_energy = best_one_hot_path()
    print("Exact best one-hot reference:")
    print(f"  q{exact_index}: {'-'.join(exact_path)}")
    print(f"  energy={exact_energy:.6f}")

    result = solve_indefinite_law_qaoa(shots=4096, seed=7, maxiter=300)
    print("\nOptimized p=2 QAOA:")
    print(f"  gammas={result.gammas}")
    print(f"  betas={result.betas}")
    print(f"  expected energy={result.expected_energy:.6f}")
    print(f"  feasible probability={result.feasible_probability:.4%}")
    print(f"  selected logical bits q0..q5={result.logical_bitstring}")
    print(f"  Qiskit count key q5..q0={result.qiskit_bitstring}")
    print(f"  selected path={'-'.join(result.selected_path)}")
    print(f"  selected energy={result.selected_energy:.6f}")
    print(f"  optimizer success={result.optimizer_success}: {result.optimizer_message}")
    print("\nSampled counts:")
    print(json.dumps(result.counts, indent=2))


if __name__ == "__main__":
    main()
