# INDEFINITE-LAW-CONJECTURE

**A research implementation of an adaptive, probabilistic, validated problem-solving framework.**

The project formalizes the proposed indefinite-law operator, written `*`, as a state-transition system. It explores adaptive method selection, estimated information gain per computational cost, probabilistic action selection, validation gates, feedback and rate consensus.

> **Research boundary:** this repository does not claim a polynomial-time algorithm for arbitrary SAT, a proof of P = NP, or a universal solver. The probability policy is a heuristic. Any complexity claim must include the cost of method discovery, scoring, validation and coordination.

## Current implementation

- Immutable problem states, information-gain scoring, softmax action selection and mandatory validation.
- CNF/DIMACS parser, DPLL with four branching heuristics, checked SAT witnesses and exhaustive UNSAT refutation trees.
- Adaptive SAT solver, UNKNOWN node-budget status, benchmark runner and regression tests.
- **Aura Scientific Lab:** safe mathematical expression evaluation, symbolic equation solving, classical physics calculations, chemical formula parsing and stoichiometric balancing, classical quantum-statevector simulation, and a live WebSocket interface with a transparent rule-based AI Teacher.
- **Research-paper interface:** an editorial paper-style workspace connecting the mathematical foundations to interactive quantum-circuit experiments, with responsive layout, circuit composition, complex-amplitude output and measurement probabilities.
- **Reproducible experiment pipeline:** deterministic seed handling, JSONL run records, controlled CPU parallelism, ablation generation, mean/sample-standard-deviation summaries, CSV/JSON/LaTeX exports, optional W&B tracking and learning-curve plots.

## Install and test

```bash
python -m pip install -e '.[dev,science,realtime]'
pytest
```

Optional experiment integrations:

```bash
python -m pip install -e '.[tracking,plots]'
```

Read [the experiment pipeline guide](docs/EXPERIMENTS.md) for callback contracts, ablation studies, artifact formats and scientific reporting requirements.

Start the local live engine:

```bash
uvicorn indefinite_law.science.realtime:app --host 127.0.0.1 --port 8765
```

Serve the browser interface in another terminal:

```bash
python -m http.server 8000 --directory web/scientific-lab
```

Open http://127.0.0.1:8000. Keep the unauthenticated development WebSocket bound to localhost; do not expose it publicly.

## Documentation

- [Consolidated research documentation](documentation.md)
- [Mathematical model](docs/MATHEMATICAL_MODEL.md)
- [SAT experimental engine](docs/SAT_EXPERIMENTS.md)
- [Aura Scientific Lab and paper interface](docs/SCIENTIFIC_LAB.md)
- [Reproducible experiment pipeline](docs/EXPERIMENTS.md)
- [Benchmark harness](benchmarks/README.md)

## Research boundary

Scientific calculations are model outputs, not experimentally verified discoveries. Stoichiometric balancing does not establish reaction feasibility or safety. Quantum circuits run on a classical statevector simulator, not quantum hardware. The included local AI Teacher uses transparent teaching rules; it does not claim LLM capabilities or scientific authority.

## License

MIT
