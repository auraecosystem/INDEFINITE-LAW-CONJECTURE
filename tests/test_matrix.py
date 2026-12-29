import pytest
from indefinite_law.matrix import MatrixInputs, evaluate

def sample(**overrides):
    values = dict(neural_activity=.7, cellular_energy=.8, cardiac_activity=.6,
                  sensory_signal=.9, environmental_em=.2, environmental_noise=.1,
                  gravity_reference=0.0, entropy_proxy=.2)
    values.update(overrides)
    return MatrixInputs(**values)

def test_evaluate_is_deterministic_and_bounded():
    result = evaluate(sample())
    assert result == evaluate(sample())
    assert all(0 <= value <= 1 for value in (
        result.body_signal_index, result.environment_index,
        result.decoder_alignment_index, result.modeled_reality_index))

@pytest.mark.parametrize("bad", [-.01, 1.01, float("nan"), float("inf")])
def test_inputs_reject_invalid_values(bad):
    with pytest.raises(ValueError):
        sample(neural_activity=bad)

def test_environmental_noise_reduces_alignment_in_this_model():
    calm = evaluate(sample(environmental_noise=0.0))
    noisy = evaluate(sample(environmental_noise=1.0))
    assert noisy.environment_index > calm.environment_index
    assert noisy.decoder_alignment_index < calm.decoder_alignment_index

def test_result_exposes_uncertainty_boundary():
    assert "illustrative" in evaluate(sample()).uncertainty
