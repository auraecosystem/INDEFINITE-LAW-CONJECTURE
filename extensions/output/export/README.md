# .export — export specification

**Status:** proposed declarative output contract.

## Purpose
Map a validated output object to a supported format and destination.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: export
source: run.results
format: json
destination: ./exports/results.json
overwrite: false
```

## Safety
Restrict destination paths, prevent traversal, apply size limits, and require authorization for remote uploads or overwrites.
