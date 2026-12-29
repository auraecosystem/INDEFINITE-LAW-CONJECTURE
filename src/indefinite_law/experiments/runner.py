"""Deterministic, auditable experiment runner."""
from __future__ import annotations
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from itertools import product
import json, math, os, random
from pathlib import Path
from typing import Callable, Mapping

@dataclass(frozen=True)
class ExperimentSpec:
    name: str
    parameters: Mapping[str, object] = field(default_factory=dict)
    def __post_init__(self):
        if not self.name or not self.name.strip():
            raise ValueError("experiment name must be non-empty")
        json.dumps(dict(self.parameters), sort_keys=True)

def seed_everything(seed: int) -> None:
    """Seed Python, NumPy and CuPy when those optional packages are installed."""
    random.seed(seed)
    try:
        import numpy as np
        np.random.seed(seed)
    except ImportError:
        pass
    try:
        import cupy as cp
        if cp.cuda.is_available():
            cp.random.seed(seed)
    except ImportError:
        pass

def _execute(payload):
    fn, spec, seed, run_id = payload
    seed_everything(seed)
    metrics = fn(dict(spec.parameters), seed, run_id)
    if not isinstance(metrics, Mapping) or not metrics:
        raise TypeError("experiment_fn must return a non-empty mapping of numeric metrics")
    normalized = {}
    for key, value in metrics.items():
        if not isinstance(key, str) or not key:
            raise ValueError("metric names must be non-empty strings")
        number = float(value)
        if not math.isfinite(number):
            raise ValueError(f"metric {key!r} is not finite: {value!r}")
        normalized[key] = number
    return {"experiment": spec.name, "parameters": dict(spec.parameters), "run_id": run_id, "seed": seed, "metrics": normalized}

def _atomic_write(path: Path, content: str) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    os.replace(temporary, path)

def run_experiments(experiment_fn: Callable[[dict, int, int], Mapping[str, float]], specs: list[ExperimentSpec], *, runs: int = 5, seed: int = 1, output_dir: str | Path = "artifacts/experiments", max_workers: int = 1, accelerator: str = "cpu", wandb_project: str | None = None) -> list[dict]:
    """Run repetitions and persist a manifest and raw JSONL records.

    Process workers are opt-in for CPU jobs. GPU jobs stay serial; multi-GPU
    scheduling requires explicit device assignment outside this generic runner.
    W&B is optional and only contacted when wandb_project is explicitly supplied.
    """
    if not specs:
        raise ValueError("at least one experiment specification is required")
    if runs < 1 or max_workers < 1:
        raise ValueError("runs and max_workers must be positive")
    accelerator = accelerator.lower()
    if accelerator not in {"cpu", "cuda", "gpu"}:
        raise ValueError("accelerator must be cpu, cuda, or gpu")
    if accelerator in {"cuda", "gpu"} and max_workers != 1:
        raise ValueError("GPU experiments are serial per process; use an explicit device scheduler")
    payloads = [(experiment_fn, spec, seed + run_id, run_id) for spec in specs for run_id in range(runs)]
    if max_workers == 1:
        records = [_execute(item) for item in payloads]
    else:
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            records = list(pool.map(_execute, payloads))
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    manifest = {"schema_version": 1, "base_seed": seed, "runs_per_spec": runs, "accelerator": accelerator, "max_workers": max_workers, "tracking": {"wandb_project": wandb_project}, "experiments": [{"name": spec.name, "parameters": dict(spec.parameters)} for spec in specs]}
    _atomic_write(destination / "manifest.json", json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    jsonl = "".join(json.dumps(row, sort_keys=True, allow_nan=False) + "\n" for row in records)
    _atomic_write(destination / "results.jsonl", jsonl)
    if wandb_project:
        try:
            import wandb
        except ImportError as exc:
            raise RuntimeError("install the tracking extra: pip install 'indefinite-law[tracking]'") from exc
        for record in records:
            run = wandb.init(project=wandb_project, name=f"{record['experiment']}-run-{record['run_id']}", config={"parameters": record["parameters"], "seed": record["seed"]}, reinit=True)
            try:
                wandb.log(record["metrics"], step=record["run_id"])
            finally:
                run.finish()
    return records

def build_ablation_specs(base_parameters: Mapping[str, object], variants: Mapping[str, list[object]], *, prefix: str = "ablation") -> list[ExperimentSpec]:
    """Build a Cartesian product of ablation values without mutating the base."""
    if not variants:
        raise ValueError("at least one ablation dimension is required")
    keys = list(variants)
    if any(not values for values in variants.values()):
        raise ValueError("ablation dimensions cannot be empty")
    specs = []
    for values in product(*(variants[key] for key in keys)):
        params = {**dict(base_parameters), **dict(zip(keys, values))}
        suffix = "__".join(f"{key}-{value}" for key, value in zip(keys, values))
        specs.append(ExperimentSpec(f"{prefix}__{suffix}", params))
    return specs
