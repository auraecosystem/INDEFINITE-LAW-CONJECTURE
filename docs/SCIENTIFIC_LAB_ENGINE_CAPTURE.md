# Scientific Lab: automatic engine records

The browser Scientific Lab uses the local FastAPI WebSocket service at /ws. Each request receives a browser-generated request ID. The server echoes the ID and reports server-side runtime on both success and failure. The browser pairs the response with the exact request payload and saves a record through experiment-ledger.js.

## Supported browser experiments

- Symbolic arithmetic: the exact expression is stored with the numeric result.
- Quantum statevector simulation: qubit count, ordered gates, measurement flag and seed (when supplied) are stored with amplitudes, probabilities and sampled outcome. This is classical simulation, not quantum hardware.
- SAT: DIMACS CNF, solver, seed and decision/node limit are stored with the result, statistics and proof certificate. DPLL and adaptive DPLL return independently checked witnesses or refutation trees; CDCL returns an independently checked RUP trace. A bounded run returns UNKNOWN rather than UNSAT.

The backend also exposes equations, physics and chemistry dispatch operations, but these are not currently presented as interactive controls in the browser paper. They can be called by a client that follows the WebSocket request protocol; they will be captured by the same generic response recorder.

## Storage and privacy

Records are saved in browser localStorage under aura.scientific-lab.experiments.v1, with a maximum of 100 most-recent records. The ledger page displays recent captures and exports individual records or the complete collection. Clearing local history is explicit and requires confirmation. The record store does not transmit data to a remote database; the browser still sends computation requests to the configured engine endpoint.

Only responses received by the browser can be captured. A disconnected request with no response is not recorded. Browser localStorage can be cleared by browser settings and is not a durable archive; export records and raw artifacts separately.

## Validation semantics

Every automatic record is classified as exploratory with validation status not_checked. The SAT engine's in-process certificate verification is included in the raw response, but it is not independent reproduction by a second implementation. A SAT result requires a checked assignment; an UNSAT result requires a checked refutation. Resource exhaustion is UNKNOWN. A record never proves a mathematical conjecture or a complexity-class separation.
