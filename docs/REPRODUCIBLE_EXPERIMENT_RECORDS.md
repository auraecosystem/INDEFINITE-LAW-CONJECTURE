# Reproducible Experiment Records

## Purpose

The Scientific Lab includes a browser-local experiment ledger at `web/scientific-lab/experiment-log.html`. It creates portable JSON records for computational runs. It complements the interactive paper and simulator; it does not replace test logs, raw datasets, source commits, or independent scientific review.

## Use

1. Serve the static directory from the repository root:

   ```bash
   python -m http.server 8000 --directory web/scientific-lab
   ```

2. Open `http://127.0.0.1:8000/experiment-log.html`.
3. Record a precise research question and distinguish the hypothesis from established facts.
4. Capture the exact inputs, parameters, random seed, code/model version, execution environment, observed output, runtime and independent validation.
5. Export the JSON record and retain it with the raw output, source revision and any datasets needed for reproduction.

The manual composer and automatic run history are browser-local. Automatic captures are written to this browser's localStorage; JSON exports are generated locally and downloaded to the user's device. The WebSocket connection sends computation requests to the configured engine, but experiment records are not uploaded to a remote record service. Clipboard export requires browser clipboard permission. When the Scientific Lab WebSocket client receives a correlated engine response, it automatically stores a record in browser `localStorage`; successful and failed runs are both retained. The engine reports a request ID and server-side runtime, while the browser records the exact submitted payload and client environment. The ledger page lists recent captures and supports per-record or collection export. Local history is limited to the most recent 100 runs and can be cleared from the ledger.

## Schema: `aura.experiment/1.0.0`

Each record contains:

- `schema`: versioned schema identifier.
- `record_id`: unique record identifier.
- `created_at`: ISO-8601 timestamp.
- `classification`: research, exploratory, benchmark or reproduction.
- `experiment`: title, domain, question, method, code/model version, exact inputs, environment, observed result, runtime, seed, validation and limitations.
- `integrity`: explicit statements that a record is not proof of correctness and that independent reproduction is not implied.

The `inputs` field preserves valid JSON as structured data. If the entered value is not valid JSON, it is preserved as a string rather than silently discarded. Empty optional values are represented as `null`.

## Minimum reproducibility checklist

- [ ] State the hypothesis and measurable outcome before interpreting the result.
- [ ] Preserve exact input data, units, parameters and preprocessing.
- [ ] Record random seeds and sampling settings where applicable.
- [ ] Pin the source commit and dependency/runtime versions.
- [ ] Record hardware and simulator/backend details where they can affect results.
- [ ] Preserve raw outputs, logs and generated artifacts separately.
- [ ] Identify an independent checker or cross-implementation comparison.
- [ ] Report failed, inconclusive and resource-limited runs.
- [ ] Repeat runs where stochastic variation matters and report the distribution, not only the best run.

## Interpretation and safety boundaries

A completed record is evidence that an execution was documented, not evidence that the hypothesis is true. A validation status of `passed` is an author-entered report and must be accompanied by inspectable checker details. The ledger does not verify those details.

For the quantum panel, statevector calculations are classical simulations unless a separately identified quantum hardware backend is used. A QAOA simulator result is not evidence of quantum advantage. For SAT, a SAT assignment must be checked against the original formula; an UNSAT result requires a sound, independently checked certificate. A node or time limit reached without a proof yields UNKNOWN, not UNSAT.

For complexity research, include method discovery, preprocessing, scoring, solver execution, proof generation, validation and coordination in the measured cost. Finite experiments on selected instances cannot settle P versus NP.

## Limitations

- The ledger automatically captures responses (including engine-reported errors) for requests issued by the Scientific Lab browser interface: symbolic arithmetic, quantum statevector simulation, and the SAT panel (DPLL, adaptive DPLL and CDCL). Captures are stored in browser localStorage, capped at 100 records, and can be exported individually or as a collection.
- Requests that disconnect or never receive a WebSocket response cannot be captured automatically. Backend operations not exposed by the browser interface still require manual records.
- Automatic captures are classified as exploratory and validation status remains not_checked; the UI does not promote them to verified research records.
- The page does not upload, sync, sign or cryptographically attest records.
- Browser timestamps and environment descriptions are user/device supplied and are not trusted attestations.
- Schema version 1.0.0 is a first stable draft; future incompatible changes require a new schema version.



## Automatic Scientific Lab engine capture

The browser interface assigns a request ID to each WebSocket request. The FastAPI service echoes that ID and reports server-side elapsed time on both successful and failed responses. The browser matches the response to its original request and writes an aura.experiment/1.0.0 record through web/scientific-lab/experiment-ledger.js.

The SAT panel accepts strict DIMACS CNF and supports dpll (deterministic variable-order DPLL), adaptive (seeded adaptive branch-heuristic selection), and cdcl (conflict-driven clause learning with RUP proof checking). For SAT, the returned assignment is checked against the original CNF. For UNSAT, the DPLL refutation tree or CDCL RUP trace is checked before the result is returned. A bounded run returns UNKNOWN and no verified certificate. The record includes the exact DIMACS input, solver settings, returned result/certificate, seed when applicable, and runtime.

Automatic records are documentation artifacts, not attestations. The independent-check field remains not_checked even when the solver's built-in certificate checker passes; that in-process check is recorded in the raw response and must not be confused with independent reproduction by another implementation.
