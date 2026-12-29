# .mod — AI model manifest

**Status:** proposed metadata/locator contract; model weights are separate artifacts.

## Purpose
Describe model identity, task, architecture, tokenizer, immutable artifact locator, hash, license, provenance, and runtime requirements.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: mod
name: example-classifier
artifact: {uri: ./artifacts/model.safetensors, sha256: <sha256>}
task: classification
runtime: {engine: onnxruntime, version: "<pinned>"}
license: <SPDX-or-reference>
```

## Safety
Verify hashes, model origin, license, and runtime compatibility. Do not commit large weights or credentials in manifests.
