# .report — report specification

**Status:** proposed declarative output contract.

## Purpose
Bind validated data to report sections, tables, charts, provenance, and export settings.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: report
title: Experiment report
sections:
  - {heading: Results, source: run.metrics, renderer: table}
  - {heading: Method, source: run.provenance, renderer: text}
```

## Quality
Label estimates, assumptions, failed checks, and incomplete runs. Preserve uncertainty and negative results; do not silently omit them.
