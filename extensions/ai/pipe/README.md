# .pipe — typed AI pipeline

**Status:** proposed workflow contract.

## Purpose
Connect typed processing/model/function steps with explicit dependencies, inputs, outputs, and failure policies.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: pipe
name: classify-and-summarize
steps:
  - {id: classify, use: model:example-classifier}
  - {id: summarize, use: fn:summarize, needs: [classify]}
outputs: [summarize.result]
```

## Safety
Validate references and cycles, enforce step-level budgets, and apply privacy policy to data passed between steps.
