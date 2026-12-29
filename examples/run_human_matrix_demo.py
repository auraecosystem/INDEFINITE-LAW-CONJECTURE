"""Run the synthetic Human–Matrix Atlas example."""
from indefinite_law import MatrixInputs, evaluate_matrix

if __name__ == "__main__":
    inputs = MatrixInputs(
        neural_activity=0.7,
        cellular_energy=0.8,
        cardiac_activity=0.6,
        sensory_signal=0.9,
        environmental_em=0.2,
        environmental_noise=0.1,
        gravity_reference=0.0,
        entropy_proxy=0.2,
    )
    print(evaluate_matrix(inputs))
