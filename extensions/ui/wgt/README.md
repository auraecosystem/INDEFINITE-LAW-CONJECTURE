# .wgt — reusable widget description

**Status:** proposed declarative UI contract.

## Purpose
Describe a reusable component's typed properties, accessible labels, events, and approved action binding.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: wgt
name: run-button
props: {label: {type: string, default: Run}}
events: [activate]
action: workflow:run-analysis
```

## Safety
Events map only to allowlisted actions. Provide keyboard support, accessible names, and explicit loading/error states.
