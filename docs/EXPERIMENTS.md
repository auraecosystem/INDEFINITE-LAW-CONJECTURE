# Reproducible experiment pipeline

This framework-neutral harness supports Aura Scientific Lab and paper benchmarks. It does not assume a specific neural-network library or claim that a simulation is a physical experiment.

## Define an experiment

~~~python
from indefinite_law.experiments import ExperimentSpec, run_experiments, summarize, export_results, export_latex

def evaluate(parameters, seed, run_id):
    # Construct and train the model here; seed framework-specific RNGs here too.
    return {"train_accuracy": 0.91, "test_accuracy": 0.87, "loss": 0.24}

specs = [ExperimentSpec("baseline", {"optimizer": "adam", "learning_rate": 1e-3})]
records = run_experiments(evaluate, specs, runs=5, seed=42, output_dir="artifacts/baseline")
summary = summarize(records)
export_results(records, "artifacts/baseline")
print(export_latex(summary, metric="test_accuracy"))
~~~

Callbacks return a non-empty mapping of finite scalar metrics. Python and NumPy are seeded by the runner; CuPy is seeded when installed and CUDA is available. Callbacks remain responsible for seeding their own framework, dataloader workers and augmentation RNGs. The runner persists manifest.json and one raw JSONL record per run, including parameters, run ID and seed.

## Ablations and parallelism

~~~python
from indefinite_law.experiments import build_ablation_specs
specs = build_ablation_specs(
    {"dataset": "fmnist", "optimizer": "adam"},
    {"learning_rate": [1e-3, 1e-4], "batch_size": [32, 64]},
)
~~~

Runs execute serially by default. CPU workloads may opt into max_workers greater than one; callbacks must be importable and pickleable. CUDA/GPU workloads are intentionally restricted to one worker per process. Multi-GPU execution requires explicit device assignment and a scheduler; generic multiprocessing is not a GPU scheduler.

## Tracking and publication outputs

Raw records are written to results.jsonl and the exact run manifest to manifest.json. export_results emits summary.json and summary.csv. export_latex returns a LaTeX table containing mean, sample standard deviation and run count. The standard deviation is descriptive, not a confidence interval. Optional learning-curve plotting uses Matplotlib and displays mean plus/minus one sample standard deviation. W&B is opt-in via wandb_project and the tracking extra; it is never contacted by default.

## Scientific reporting requirements

For each paper result, report dataset provenance and split protocol, model/code revision, hardware, package versions, hyperparameters, seed policy, independent run count, metric definitions, uncertainty, exclusions and failed runs. Do not tune on the test set. Averages across seeds do not establish statistical significance or generalization. This runner does not choose the evaluation protocol for a model.
