# .dba — database attachment manifest

**Status:** proposed declarative connection contract.

## Purpose
Describe a local database attachment or external connection with driver, target, and secret references.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: dba
name: research-store
driver: sqlite
target: ./data/research.sqlite
credentials_ref: null
permissions: [read]
```

## Safety
Never embed passwords or tokens. Network database access must be explicitly allowlisted and least-privileged.
