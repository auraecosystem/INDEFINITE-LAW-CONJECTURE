# .infer — inference request specification

**Status:** proposed declarative request format.

## Purpose
Bind a model reference to an input, runtime parameters, output schema, and resource budget.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: infer
model: model:example-classifier
input: dataset:sample-001
parameters: {max_tokens: 256, temperature: 0}
output_schema: classification-result/1
```

## Safety
Check model/input compatibility and enforce token, time, memory, and privacy limits. Record model and input hashes for reproducibility.
