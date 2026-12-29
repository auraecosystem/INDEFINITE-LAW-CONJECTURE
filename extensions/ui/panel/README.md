# .panel — dashboard panel description

**Status:** proposed declarative UI contract.

## Purpose
Describe an approved layout of visual components and bindings to validated workflow outputs.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: panel
title: SAT experiment
components:
  - {type: metric, source: run.sat_count}
  - {type: table, source: run.results}
```

## Safety and accessibility
Do not embed arbitrary scripts. Validate component types and data access. Require accessible labels, keyboard navigation, and clear loading/error states.
