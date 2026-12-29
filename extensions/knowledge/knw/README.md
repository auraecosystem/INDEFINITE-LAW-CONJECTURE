# .knw — knowledge and ontology document

**Status:** proposed structured knowledge contract.

## Purpose
Store versioned vocabularies, ontologies, and knowledge-graph facts with stable identifiers and source provenance.

## Example
```json
{
  "format": "aura.knowledge",
  "format_version": "1.0",
  "concepts": [{"id": "ilc:information-gain", "label": "Information gain"}],
  "relations": []
}
```

## Safety and quality
Distinguish facts, hypotheses, and derived statements. Preserve citations, licensing, timestamps, and confidence/uncertainty where relevant.
