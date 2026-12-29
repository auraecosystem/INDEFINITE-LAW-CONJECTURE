# .fn — callable function manifest

**Status:** proposed declarative contract.

## Purpose
Describe a reusable callable function, its implementation reference, typed inputs/outputs, dependencies, and required capabilities.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: fn
name: gain-per-cost
implementation: {language: python, module: metrics, function: gain_per_cost}
inputs: {gain: number, cost: {type: number, exclusiveMinimum: 0}}
outputs: {score: number}
permissions: []
```

## Runtime and safety
The manifest is not executable by itself. Resolve implementation only from allowlisted packages; validate inputs and outputs; apply time, memory, and capability limits.
