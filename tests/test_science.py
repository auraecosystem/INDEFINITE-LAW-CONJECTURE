import math
import pytest
from indefinite_law.science import evaluate_expression,kinetic_energy,potential_energy,force,vector_angle,parse_formula,balance_reaction,zero_state,apply_gate,apply_cnot,probabilities,measure,AITeacher

def test_safe_math_and_rejects_python_execution():
    assert evaluate_expression("atan(1)+sqrt(9)")==pytest.approx(math.pi/4+3)
    with pytest.raises(ValueError): evaluate_expression("__import__('os').system('id')")
def test_physics_si_calculations():
    assert kinetic_energy(5,10)==250
    assert potential_energy(2,3)==pytest.approx(58.8399)
    assert force(2,[1,-2])==[2,-4]
    assert vector_angle([1,0],[0,1])==pytest.approx(math.pi/2)
def test_formula_parser_nested_groups():
    assert parse_formula("Ca(OH)2")=={"Ca":1,"O":2,"H":2}
def test_balances_water_formation():
    result=balance_reaction(["H2","O2"],["H2O"])
    assert result["reactants"]==[2,1] and result["products"]==[2]
def test_bell_state_and_measurement():
    state=apply_gate(zero_state(2),"H",0); state=apply_cnot(state,0,1)
    assert probabilities(state)==pytest.approx([.5,0,0,.5])
    assert measure(state,seed=3)["outcome"] in {"00","11"}
def test_teacher_discloses_limitations():
    t=AITeacher().teach("chemistry","balance reaction")
    assert t["role"]=="local_rule_based_teacher" and "experimental evidence" in t["limitations"]


def test_engine_record_matches_ledger_schema_and_marks_unverified():
    from indefinite_law.experiments.records import SCHEMA, build_engine_record

    record = build_engine_record(
        {"type": "quantum", "num_qubits": 1, "gates": [], "seed": 7},
        {"num_qubits": 1, "probabilities": [1.0, 0.0]},
        runtime_ms=2.5,
    )
    assert record["schema"] == SCHEMA == "aura.experiment/1.0.0"
    assert record["classification"] == "exploratory"
    assert record["experiment"]["inputs"]["seed"] == 7
    assert record["experiment"]["runtime_ms"] >= 0
    assert record["experiment"]["validation"]["status"] == "not_checked"
    assert "classical statevector" in record["experiment"]["limitations"]
