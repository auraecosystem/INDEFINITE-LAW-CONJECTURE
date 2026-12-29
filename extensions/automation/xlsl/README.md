# .xlsl — general Aura workflow

**Status:** proposed primary workflow contract; the runtime DSL is not yet implemented here.

## Purpose
Describe typed workflow steps, dependencies, bindings, budgets, outputs, and failure behavior.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: xlsl
name: sat-experiment
inputs: {cnf_path: string}
steps:
  - {id: parse, type: parse, action: sat.parse_dimacs, input: ${inputs.cnf_path}}
  - {id: solve, type: task, action: sat.solve, needs: [parse], budget: {seconds: 10}}
outputs: [solve.result]
```

## Step kinds
Supported specification vocabulary includes task, loop, cond, batch, llm, fn, pipe, train, fetch, parse, transform, store, api, hook, shell, notify, report, visual, and export. These are step kinds, not separate filename suffixes.

## Safety
Parse as data; validate references and graph structure; enforce allowlisted actions, budgets, and permissions before execution.
