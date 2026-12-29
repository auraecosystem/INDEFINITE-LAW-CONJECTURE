# INDEFINITE-LAW-CONJECTURE

**A research implementation of an adaptive, probabilistic, validated problem-solving framework.**

The project formalizes the proposed indefinite-law operator, written `*`, as a state-transition system. It explores adaptive method selection, estimated information gain per computational cost, probabilistic action selection, validation gates, feedback, and rate consensus.

> **Research boundary:** this repository does not claim a polynomial-time algorithm for arbitrary SAT, a proof of P = NP, or a universal solver. The probability policy is a heuristic. Any complexity claim must include the cost of method discovery, scoring, validation, and coordination.

## Current implementation

- Immutable problem states, information-gain scoring, softmax action selection and mandatory validation.
- CNF/DIMACS parser, DPLL with four branching heuristics, checked SAT witnesses and exhaustive UNSAT refutation trees.
- Adaptive SAT solver, UNKNOWN node-budget status, benchmark runner and regression tests.
- **Aura Scientific Lab:** safe mathematical expression evaluation, symbolic equation solving, classical physics calculations, chemical formula parsing and stoichiometric balancing, quantum statevector simulation, and a live WebSocket interface with a transparent AI Teacher.

## Install and test

~~~bash
python -m pip install -e '.[dev,science,realtime]'
pytest
~~~

Start the local live engine:

~~~bash
uvicorn indefinite_law.science.realtime:app --host 127.0.0.1 --port 8765
~~~

Open `web/scientific-lab/index.html` through a local static HTTP server. Keep the unauthenticated development WebSocket bound to localhost; do not expose it publicly.

## Documentation

- [Consolidated research documentation](documentation.md)
- [Mathematical model](docs/MATHEMATICAL_MODEL.md)
- [SAT experimental engine](docs/SAT_EXPERIMENTS.md)
- [Aura Scientific Lab](docs/SCIENTIFIC_LAB.md)
- [Benchmark harness](benchmarks/README.md)

## Research boundary

Scientific calculations are model outputs, not experimentally verified discoveries. Stoichiometric balancing does not establish reaction feasibility or safety. Quantum circuits run on a classical statevector simulator, not quantum hardware. The included local AI Teacher uses transparent teaching rules; it does not claim LLM capabilities or scientific authority.

## License

MIT
