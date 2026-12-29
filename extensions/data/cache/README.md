# .cache — disposable cache snapshot

**Status:** proposed cache envelope; cache is never authoritative storage.

## Purpose
Hold namespaced intermediate results with expiry and source identity for safe reuse.

## Example
```json
{
  "format": "aura.cache",
  "format_version": "1.0",
  "namespace": "benchmarks",
  "expires_at": "<ISO-8601>",
  "source_sha256": "<sha256>",
  "entries": {}
}
```

## Safety
Cache must be safe to delete and rebuild. Do not store secrets unless encrypted using a separately managed key.
