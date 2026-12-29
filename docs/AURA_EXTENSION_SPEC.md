# Aura Extension System

**Status:** proposed, versioned format specification. This documentation does not claim a runtime loader exists.

## Purpose
Aura extensions are inspectable artifacts for research workflows, scientific computing, AI orchestration, data, UI descriptions, and integrations.

## Design rules
1. UTF-8 text formats; explicit format ID and version.
2. Separate code, data, model weights, credentials, and serialized state.
3. Registration and preview never execute code or perform network operations.
4. Parse and validate before execution; enforce least-privilege permissions.
5. Record provenance, dependencies, seeds, input/output hashes, and runtime versions.
6. Treat all artifacts and remote responses as untrusted.

## Common manifest envelope
```yaml
format: aura.extension
format_version: "1.0"
kind: xlsl
name: example-workflow
description: Demonstration only
runtime: {engine: aura, min_version: "0.1"}
inputs: {}
outputs: {}
permissions: []
dependencies: []
```

## Catalog
See [extensions/README.md](../extensions/README.md) and [registry.json](../extensions/registry.json) for the catalog. Individual format contracts live in `extensions/<category>/<extension>/README.md`.

## Workflow step kinds
`task`, `loop`, `cond`, `batch`, `llm`, `fn`, `pipe`, `train`, `fetch`, `parse`, `transform`, `store`, `api`, `hook`, `shell`, `notify`, `report`, `visual`, and `export` are step kinds inside `.xlsl`, not independent suffixes.

## Security
- Never deserialize untrusted Python pickle data.
- Keep credentials in a secret manager; commit only sanitized `.env.example` files.
- Require allowlists for network hosts, filesystem paths, shell executables, and external actions.
- Execute code only in a sandbox with resource limits and audit logs.
- Validate file size, parser behavior, timeouts, and dependency versions.

## Implementation boundary
This repository contains the Indefinite Law research engine. The Aura catalog added here is a format-contract/documentation layer. A future host must implement parsers, schemas, permission enforcement, runtime adapters, compatibility checks, and conformance tests before extensions can be called plug-and-play.

## Research boundary
Math, quant, statistics, optimization, and AI outputs are evidence-bearing computations, not automatic proofs. Any complexity claim must charge discovery, scoring, validation, and coordination costs. The project does not claim P = NP or a polynomial-time SAT solver.
