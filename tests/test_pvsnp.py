import json
from pathlib import Path
from indefinite_law import CNF
from indefinite_law.pvsnp import analyze_cnf, write_evidence

def test_three_lanes_and_evidence(tmp_path):
    cnf=CNF(3,((1,2),(-1,3),(-2,3)))
    report=analyze_cnf(cnf,seed=10,random_trials=3)
    assert report["interpretation"]["p_vs_np_status"]=="OPEN"
    assert report["three_solutions"]["deterministic"]["verified"] is True
    assert len(report["three_solutions"]["probabilistic_guess"]["trials"])==3
    assert report["three_solutions"]["best_verified"]["verified"] is True
    files=write_evidence(report,tmp_path)
    saved=json.loads(Path(files["report"]).read_text())
    assert saved["problem"]["input_sha256"]==report["problem"]["input_sha256"]
    assert "flowchart TD" in Path(files["mermaid"]).read_text()
    assert "<svg" in Path(files["svg"]).read_text()

def test_budget_exhaustion_is_unknown_not_unsat():
    cnf=CNF(2,((1,2),(1,-2),(-1,2),(-1,-2)))
    report=analyze_cnf(cnf,random_trials=2,node_limit=1)
    assert report["three_solutions"]["deterministic"]["status"]=="UNKNOWN"
    assert report["three_solutions"]["deterministic"]["verified"] is None
    assert report["three_solutions"]["best_verified"]["verified"] is None
