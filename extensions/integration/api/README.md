# .api — API connector declaration

**Status:** proposed declarative integration contract.

## Purpose
Describe an allowlisted remote service, base URL, permitted methods, authentication reference, timeout, and response schema.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: api
name: research-metadata
base_url: https://api.example.org
allowed_methods: [GET]
auth_ref: null
timeout_seconds: 10
```

## Safety
Enforce TLS, host allowlists, redirect checks, request/response size limits, rate limits, and secret-manager authentication.
