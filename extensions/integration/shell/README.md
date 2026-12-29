# .shell — restricted shell task declaration

**Status:** proposed restricted execution contract; arbitrary shell strings are not a safe default.

## Purpose
Request an approved executable with structured arguments, working directory, resource budget, and approval requirement.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: shell
executable: python
arguments: ["-m", "pytest"]
working_directory: ./
requires_approval: true
```

## Safety
Run only in an isolated sandbox with executable allowlists, fixed working directory, resource limits, no ambient secrets, and explicit approval.
