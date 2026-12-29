# Format status and implementation boundary

The suffixes and payload contracts in this directory are proposed specifications. They are not evidence that this repository currently ships a general-purpose Aura extension loader.

- `.R` uses standard R source semantics.
- `.ser` is a versioned container contract, not a promise that arbitrary serialized objects are safe to load.
- `.mod` is model metadata/locator; model weights are separate artifacts.
- `.db` is a database artifact; `.dba` is a connection/attachment manifest.
- `.xlsmath`, `.xlsquant`, `.xlsstat`, and `.xlsopt` are domain-specific workflow specifications.
- `.xlsl.task`, `.xlsl.loop`, and similar names are step kinds inside `.xlsl`, not separate suffixes.

A future runtime must implement parsers, schema validation, dependency resolution, permission enforcement, sandbox adapters, compatibility checks, and conformance tests before declaring support.
