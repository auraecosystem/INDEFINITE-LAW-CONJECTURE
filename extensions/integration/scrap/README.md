# .scrap — governed web extraction declaration

**Status:** proposed declarative integration contract.

## Purpose
Describe a constrained extraction from an allowed public origin, including selectors or structured extraction rules and output schema.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: scrap
source: https://example.org/public-dataset
allowed_domains: [example.org]
extract: {title: h1, links: a@href}
output: dataset:page-metadata
```

## Safety
Respect access controls, terms, robots directives, privacy, and rate limits. Never bypass authentication or anti-abuse controls.
