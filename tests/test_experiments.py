import json
import pytest
from indefinite_law.experiments import ExperimentSpec, build_ablation_specs, export_latex, export_results, run_experiments, summarize

def toy_experiment(parameters, seed, run_id):
    return {"test_accuracy": parameters["accuracy"] + (seed % 3) * 0.01, "loss": 1.0 / (run_id + 1)}

def test_runner_persists_reproducible_records(tmp_path):
    specs = [ExperimentSpec("baseline", {"accuracy": 0.8})]
    first = run_experiments(toy_experiment, specs, runs=3, seed=7, output_dir=tmp_path / "a")
    second = run_experiments(toy_experiment, specs, runs=3, seed=7, output_dir=tmp_path / "b")
    assert first == second
    assert len(first) == 3
    assert len((tmp_path / "a" / "results.jsonl").read_text().splitlines()) == 3
    assert json.loads((tmp_path / "a" / "manifest.json").read_text())["base_seed"] == 7

def test_summary_and_exports(tmp_path):
    records = run_experiments(toy_experiment, [ExperimentSpec("baseline", {"accuracy": 0.8})], runs=3, seed=1, output_dir=tmp_path)
    stats = summarize(records)["baseline"]["test_accuracy"]
    assert stats["n"] == 3 and stats["std"] > 0
    export_results(records, tmp_path / "exports")
    assert (tmp_path / "exports" / "summary.csv").exists()
    assert (tmp_path / "exports" / "summary.json").exists()
    latex = export_latex(summarize(records))
    assert r"\begin{table}" in latex and r"\pm" in latex

def test_ablation_cartesian_product_does_not_mutate_base():
    base = {"optimizer": "adam"}
    specs = build_ablation_specs(base, {"lr": [0.01, 0.001], "batch": [16, 32]})
    assert len(specs) == 4
    assert base == {"optimizer": "adam"}

def test_gpu_parallelism_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="GPU experiments are serial"):
        run_experiments(toy_experiment, [ExperimentSpec("x", {"accuracy": 1})], runs=2, max_workers=2, accelerator="cuda", output_dir=tmp_path)

def test_non_finite_metrics_are_rejected(tmp_path):
    def bad(parameters, seed, run_id):
        return {"accuracy": float("nan")}
    with pytest.raises(ValueError, match="not finite"):
        run_experiments(bad, [ExperimentSpec("bad", {})], output_dir=tmp_path)
