# .ser — serialized state/checkpoint

**Status:** proposed container contract; codec is declared per artifact.

## Purpose
Store workflow state, experiment checkpoints, and model-adjacent metadata in a versioned, integrity-checked envelope.

## Example (JSON codec)
```json
{
  "format": "aura.serialized-state",
  "format_version": "1.0",
  "codec": "json",
  "schema": "aura.work-state/1",
  "payload": {"iteration": 3, "status": "active"},
  "sha256": "<computed-at-write-time>"
}
```

## Safety
The suffix does not make arbitrary object deserialization safe. Never load untrusted Python pickle. Verify hashes, allowlist codecs, validate schemas, and reject unknown versions.
