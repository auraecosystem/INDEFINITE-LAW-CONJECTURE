# Aura Scientific Lab

This package adds live computational science modules to the Indefinite-Law research framework. Domain engines calculate; domain-specific validators and independent evidence determine whether a result is trustworthy.

## Engines

- Mathematics: safe arithmetic parsing (no Python eval), trigonometric functions including atan/atan2, and optional SymPy symbolic equation solving.
- Physics: kinetic/potential energy, Newton's second law, and vector angles in SI units.
- Chemistry: nested molecular-formula parsing and exact stoichiometric balancing. Balancing does not predict reaction feasibility, kinetics, yield, selectivity, or safety.
- Quantum: classical statevector simulation for up to 10 qubits; H/X/Y/Z/S/T, CNOT, probability distributions and seeded measurement. Qubit 0 is the most-significant tensor factor. This is not quantum hardware.
- AI Teacher: transparent local teaching rules; it is explicitly not an LLM, scientific oracle, or experimental verifier.

## Install and run

    python -m pip install -e '.[science,realtime,dev]'
    pytest
    uvicorn indefinite_law.science.realtime:app --host 127.0.0.1 --port 8765

Open the static client in web/scientific-lab through a local HTTP server. It connects to ws://127.0.0.1:8765/ws. The development WebSocket has no authentication; keep it bound to localhost and do not expose it publicly.

## WebSocket payloads

    {"type":"math","expression":"atan(1)+sqrt(9)"}
    {"type":"physics","operation":"kinetic_energy","mass_kg":5,"velocity_m_s":10}
    {"type":"chemistry","operation":"balance","reactants":["H2","O2"],"products":["H2O"]}
    {"type":"quantum","num_qubits":2,"gates":[{"name":"H","qubit":0},{"name":"CNOT","control":0,"target":1}]}

## Research discipline

Record exact inputs, units, assumptions, model versions, seeds, tolerances, data provenance, independent checks, uncertainty, and failure modes. Simulated predictions are not experimental discoveries. Never physically mix unknown substances based on generated suggestions; use validated hazard information, institutional procedures, and qualified supervision.

## Connection to the Indefinite Law

Scientific modules may be exposed as candidate Actions, but accepted transitions still require independent domain-specific ValidationResult checks. Adaptive selection scores are heuristics, not proof of correctness, novelty, or polynomial-time complexity.
