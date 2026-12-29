# .train — training job specification

**Status:** proposed declarative job format; does not start training by itself.

## Purpose
Record model and dataset references, train/validation split, seed, hyperparameters, compute requirements, metrics, and output checkpoint location.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: train
model: model:example-classifier
data: dataset:training-v1
split: {train: train, validation: validation}
seed: 42
parameters: {epochs: 3, batch_size: 16}
output: ./artifacts/run-001
```

## Safety and reproducibility
Record dataset lineage, licensing/consent, environment, hardware, and evaluation metrics. Apply resource budgets and prevent accidental overwrite of prior checkpoints.
