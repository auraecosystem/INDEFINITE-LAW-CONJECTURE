import pytest

from indefinite_law import CNF, ResolutionProof, ResolutionStep, verify_resolution_proof


def test_resolution_kernel_accepts_a_valid_refutation():
    cnf = CNF(2, ((1, 2), (-1, 2), (1, -2), (-1, -2)))
    proof = ResolutionProof((
        ResolutionStep(0, 1, 1),
        ResolutionStep(2, 3, 1),
        ResolutionStep(4, 5, 2),
    ), final_clause_index=6)
    assert verify_resolution_proof(cnf, proof)


def test_resolution_kernel_accepts_an_input_empty_clause():
    cnf = CNF(1, ((), (1,)))
    assert verify_resolution_proof(cnf, ResolutionProof((), 0))


def test_resolution_kernel_rejects_wrong_pivot_and_forward_references():
    cnf = CNF(2, ((1, 2), (-1, 2)))
    wrong_pivot = ResolutionProof((ResolutionStep(0, 1, 2),), 2)
    forward = ResolutionProof((ResolutionStep(0, 3, 1),), 2)
    assert not verify_resolution_proof(cnf, wrong_pivot)
    assert not verify_resolution_proof(cnf, forward)


def test_resolution_kernel_rejects_nonempty_conclusion():
    cnf = CNF(2, ((1, 2), (-1, 2)))
    proof = ResolutionProof((ResolutionStep(0, 1, 1),), 2)
    assert not verify_resolution_proof(cnf, proof)


def test_resolution_kernel_enforces_optional_step_budget():
    cnf = CNF(1, ((1,), (-1,)))
    proof = ResolutionProof((ResolutionStep(0, 1, 1),), 2)
    assert verify_resolution_proof(cnf, proof)
    assert not verify_resolution_proof(cnf, proof, max_steps=0)
    assert not verify_resolution_proof(cnf, proof, max_steps=-1)


def test_resolution_step_rejects_invalid_indices_and_pivots():
    with pytest.raises(ValueError):
        ResolutionStep(-1, 0, 1)
    with pytest.raises(ValueError):
        ResolutionStep(0, 0, 1)
    with pytest.raises(ValueError):
        ResolutionStep(0, 1, 0)
    with pytest.raises(TypeError):
        ResolutionStep(True, 1, 1)
