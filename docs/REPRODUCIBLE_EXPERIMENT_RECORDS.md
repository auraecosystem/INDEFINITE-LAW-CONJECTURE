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

The page performs no network requests for record storage. The export is generated locally in the browser and downloaded to the user's device. Clipboard export requires browser clipboard permission. When the Scientific Lab WebSocket client receives a correlated engine response, it automatically stores a record in browser `localStorage`; successful and failed runs are both retained. The engine reports a request ID and server-side runtime, while the browser records the exact submitted payload and client environment. The ledger page lists recent captures and supports per-record or collection export. Local history is limited to the most recent 100 runs and can be cleared from the ledger.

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

- The ledger is a static client-side form; it does not automatically intercept or persist runs from the Scientific Lab WebSocket engine.
- The user must copy exact inputs and outputs into the record.
- The page does not upload, sync, sign or cryptographically attest records.
- Browser timestamps and environment descriptions are user/device supplied and are not trusted attestations.
- Schema version 1.0.0 is a first stable draft; future incompatible changes require a new schema version.

