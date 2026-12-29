# .xlsstat — statistical analysis workflow

**Status:** proposed domain workflow contract.

## Purpose
Describe descriptive statistics, probability models, estimation, regression, and hypothesis-testing workflows.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: xlsstat
data: dataset:experiment-v1
analysis:
  - {id: fit, op: regression.linear, target: outcome, features: [x1, x2]}
validation: {method: holdout, seed: 42}
outputs: [fit.metrics]
```

## Evidence
Declare sampling design, assumptions, uncertainty intervals, multiple-testing policy, and whether results are exploratory or confirmatory.
