# SAT benchmark corpus

This directory is a manifest-driven runner for local DIMACS benchmark collections. It deliberately does not vendor large competition archives or assume their redistribution licenses.

## Obtain and prepare instances

1. Choose a SAT Competition archive from the official [SAT Competition site](https://satcompetition.github.io/).
2. Review the archive's license and citation requirements before downloading or redistributing any instance.
3. Place selected DIMACS `.cnf` files under a local `instances/` directory.
4. Copy `manifest.example.json` to `manifest.json` and replace the example path with each actual relative path. Record the competition year, track, benchmark ID, and source for every instance.

## Run

Install the optional independent-solver dependency and run:

~~~bash
python -m pip install -e ".[dev,verification]"
python benchmarks/run_corpus.py benchmarks/corpus/manifest.json \
  --restart-interval 100 --reduce-interval 200 \
  --output artifacts/sat-competition-results.json
~~~

The runner compares the experimental solver with PySAT's Glucose3 implementation. It independently verifies every SAT assignment or RUP UNSAT proof before marking a certificate verified. UNKNOWN is kept distinct and is not counted as agreement or disagreement. Results include instance SHA-256 hashes, solver status, elapsed time, and CDCL counters.

The sample manifest is a template, not a bundled benchmark corpus. The CI smoke manifest uses two tiny repository-owned formulas solely to exercise the runner. No performance claim should be made until a named, licensed, versioned collection has been evaluated and the full manifest/results are published.
