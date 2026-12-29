# .xlsopt — optimization workflow

**Status:** proposed domain workflow contract.

## Purpose
Describe decision variables, objective, constraints, solver configuration, and independent feasibility checks.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: xlsopt
variables: {x: {type: integer, min: 0, max: 10}}
objective: {sense: minimize, expression: x}
constraints: [{expression: x >= 3}]
solver: {name: scipy, time_limit_seconds: 5}
```

## Evidence
Report solver status, feasibility, optimality gap, tolerances, and timeout separately. A feasible solution is not necessarily globally optimal.
