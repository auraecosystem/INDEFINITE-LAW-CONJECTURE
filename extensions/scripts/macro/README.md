# .macro — approved action sequence

**Status:** proposed declarative contract.

## Purpose
Describe a finite sequence of named, allowlisted actions with explicit arguments and failure behavior.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: macro
name: validate-and-report
steps:
  - action: dataset.validate
    with: {strict: true}
  - action: report.render
    with: {template: summary}
on_error: stop
```

## Safety
Never evaluate arbitrary command strings or dynamically import paths. Destructive or externally visible actions require explicit approval and audit logging.
