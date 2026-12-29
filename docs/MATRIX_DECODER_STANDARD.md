# Matrix-Decoder Technology Standard (MDTS) — Draft 0.1

**Class:** research interoperability proposal. **Status:** draft; not a validated scientific or medical standard.

## 1. Scope

MDTS defines a minimal data contract for exchanging Human–Matrix Atlas experiment records: metadata, normalized signal proxies, model outputs, and validation status. It does not standardize consciousness measurement, medical diagnosis, or physical manipulation.

## 2. Required fields

Each record includes schema_version, record_id, timestamp (ISO 8601 with timezone), source, synthetic (boolean), units, calibration, signals, model identifier/version, outputs, uncertainty, and consent_basis when human data is involved.

## 3. Normalization

The demonstration model requires normalized numeric inputs in [0, 1]. Retain original values and units separately. Document normalization method, reference population, clipping, missing-value policy, and calibration. Missing values must not silently become zero.

## 4. Validation

A conforming implementation must reject non-finite and out-of-range values; preserve provenance and synthetic-data labels; expose model version and coefficients; distinguish measured, derived, estimated, and hypothetical fields; and avoid presenting outputs as direct measurements of consciousness or reality. Safety-critical device control is outside this draft.

## 5. Privacy and safety

Minimize and protect human physiological data under applicable law and ethics requirements. Do not upload identifiable health data to public examples. This standard does not authorize fainting, oxygen deprivation, induced near-death states, or unapproved medical interventions.

## 6. Versioning and conformance

Breaking field/normalization changes require a major version. Additive optional metadata uses a minor version. Editorial corrections use a patch version. “MDTS draft 0.1 compatible” is a project-level interoperability claim, not external certification.
