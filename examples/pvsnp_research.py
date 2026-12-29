"""Run reproducible P-vs-NP experiments on a DIMACS CNF file."""
import argparse, json
from pathlib import Path
from indefinite_law import CNF
from indefinite_law.pvsnp import analyze_cnf, write_evidence

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("formula",type=Path)
    p.add_argument("--seed",type=int,default=7)
    p.add_argument("--trials",type=int,default=12)
    p.add_argument("--node-limit",type=int,default=None)
    p.add_argument("--output-dir",type=Path,default=Path("artifacts/pvsnp"))
    a=p.parse_args()
    report=analyze_cnf(CNF.from_file(a.formula),seed=a.seed,random_trials=a.trials,node_limit=a.node_limit)
    files=write_evidence(report,a.output_dir)
    print(json.dumps({"status":report["interpretation"]["p_vs_np_status"],
      "deterministic":{k:report["three_solutions"]["deterministic"][k] for k in ("status","verified","elapsed_seconds")},
      "probabilistic_verified_trials":report["three_solutions"]["probabilistic_guess"]["verified_trials"],
      "best_verified_source":report["three_solutions"]["best_verified"].get("selected_from"),
      "evidence_files":files},indent=2))

if __name__=="__main__": main()
