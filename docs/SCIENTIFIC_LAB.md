# Aura Scientific Lab

The Scientific Lab is the interactive computational companion to the Indefinite Law research project. The browser client is designed as a paper-led research workspace: a typeset mathematical paper sits beside live experiment controls, so the theoretical model and executable demonstrations remain visible together.

## Engines

- Mathematics: safe arithmetic parsing (no Python `eval`), trigonometric functions including atan/atan2, and optional SymPy symbolic equation solving.
- Physics: kinetic/potential energy, Newton's second law, and vector angles in SI units.
- Chemistry: nested molecular-formula parsing and exact stoichiometric balancing. Balancing does not predict reaction feasibility, kinetics, yield, selectivity, or safety.
- Quantum: classical statevector simulation for up to 10 qubits; H/X/Y/Z/S/T, CNOT, probability distributions and seeded measurement. Qubit 0 is the most-significant tensor factor. This is not quantum hardware.
- AI Teacher: transparent local teaching rules; it is explicitly not an LLM, scientific oracle, or experimental verifier.

## Install and run

```bash
python -m pip install -e '.[science,realtime,dev]'
pytest
uvicorn indefinite_law.science.realtime:app --host 127.0.0.1 --port 8765
```

In another terminal, serve the static client:

```bash
python -m http.server 8000 --directory web/scientific-lab
```

Open http://127.0.0.1:8000. The browser connects to `ws://127.0.0.1:8765/ws`. When serving the page over HTTPS, configure a secure WebSocket endpoint using the `?engine=wss://your-host.example/ws` query parameter. The development WebSocket has no authentication; keep it bound to localhost and do not expose it publicly without adding authentication, origin checks, rate limits and deployment hardening.

## Quantum paper workflow

1. Read the paper sections for the operator, information-gain estimate, probabilistic selection and research boundaries.
2. Choose one to four qubits and add single-qubit gates or a CNOT to the circuit sequence.
3. Run the simulation to inspect complex amplitudes and basis-state probabilities.
4. Optionally sample a measurement. The displayed probability distribution is calculated before collapse.
5. Record the exact circuit, seed, assumptions and environment when comparing runs.

The UI is a browser client for the existing FastAPI WebSocket service; it does not add a separate solver or silently substitute simulated data when the engine is offline.

## WebSocket payloads

```json
{"type":"math","expression":"atan(1)+sqrt(9)"}
{"type":"physics","operation":"kinetic_energy","mass_kg":5,"velocity_m_s":10}
{"type":"chemistry","operation":"balance","reactants":["H2","O2"],"products":["H2O"]}
{"type":"quantum","num_qubits":2,"gates":[{"name":"H","qubit":0},{"name":"CNOT","control":0,"target":1}]}
```

## Research discipline

Record exact inputs, units, assumptions, model versions, seeds, tolerances, data provenance, independent checks, uncertainty and failure modes. Simulated predictions are not experimental discoveries. Never physically mix unknown substances based on generated suggestions; use validated hazard information, institutional procedures and qualified supervision.

## Connection to the Indefinite Law

Scientific modules may be exposed as candidate Actions, but accepted transitions still require independent domain-specific ValidationResult checks. Adaptive selection scores are heuristics, not proof of correctness, novelty or polynomial-time complexity.


## Automatic experiment records

Every successful WebSocket computation now includes an `experiment_record` using the same `aura.experiment/1.0.0` schema as the browser ledger. The browser client stores these records in its own local storage and provides **Export run records** to download a JSON collection. Records are not uploaded to a server or synced across browsers. Export before clearing browser data; local storage can be unavailable or full.

Automatic records preserve the submitted request as inputs, the observed engine result, Python/platform metadata, package version when installed, and measured dispatch runtime. Validation is always marked `not_checked`; automatic capture is not independent verification. The record classification is `exploratory`. The current WebSocket engine supports math, equations, physics, chemistry and its classical quantum simulator. It does not expose SAT or the separate QAOA solver through this endpoint, so those runs are not automatically captured here.
