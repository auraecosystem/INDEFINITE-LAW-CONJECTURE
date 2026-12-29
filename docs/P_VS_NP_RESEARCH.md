# P versus NP research workbench

## Formal definition

P is the class of decision languages decidable by a deterministic Turing machine in polynomial time. NP is the class of decision languages whose YES instances have polynomial-length certificates verifiable by a deterministic polynomial-time algorithm.

\[
P = \bigcup_{k\geq 1} \mathrm{DTIME}(n^k)
\]
\[
x \in L \iff \exists y,\ |y|\leq p(|x|): V(x,y)=1
\]

The open question is \(P\stackrel{?}{=}NP\). The known inclusion is \(P\subseteq NP\); neither equality nor strict containment has been proved.

A fast implementation on finite benchmarks is not a proof. Equality would follow from a deterministic polynomial-time algorithm for one NP-complete problem, with correctness and a worst-case polynomial bound over every input. Inequality requires a rigorous superpolynomial lower bound against all deterministic polynomial-time algorithms in the standard model.

## Indefinite Law execution formula

The operator * is treated as an adaptive control loop, not free computational power:

\[
S_{t+1}=V(T_{a_t}(S_t)),\qquad a_t\sim\operatorname{Softmax}(s_i/\tau)
\]
\[
s_i=\frac{\widehat{IG}_i}{\widehat C_i},\qquad
IG_i=\log_2\left(\frac{N_{\mathrm{before}}}{N_{\mathrm{after}}}\right)
\]

Information gain is exact only when finite search-space counts are known. Otherwise scores are heuristics. Selection, transformations, verification and evidence collection all consume resources and must be included in complexity accounting.

## Three execution tracks

1. Deterministic: fixed maximum-occurrence DPLL. Complete if allowed to finish, but worst-case exponential.
2. Probabilistic / guessing: repeat adaptive branch-heuristic selection with recorded seeds. Randomization changes variable order; DPLL still explores both truth values.
3. Best verified: select the independently verified run with the fewest search nodes, then shortest measured runtime. This is a portfolio result, not a complexity guarantee.

SAT witnesses are checked against the original CNF. UNSAT requires a checked exhaustive DPLL refutation tree. A node-budget stop is UNKNOWN, never UNSAT. The proof tree may be exponential.

## Root analysis and domain techniques

The report records input hash, dimensions, literal count and provenance. It does not invent creator, device, cause or origin from a CNF formula. Unknown provenance stays explicitly unknown.

Logic and discrete mathematics encode constraints; probability and statistics compare seeded runs; optimization selects branching heuristics; symbolic mathematics derives equations. Physics is applicable only where meaningful physical state variables and units exist. The repository's optional QAOA and statevector tools are quantum-computing experiments, not evidence of quantum advantage or a classical polynomial-time SAT algorithm.

## Run

\`\`\`bash
python -m pip install -e '.[dev]'
pytest
python examples/pvsnp_research.py examples/sat_simple.cnf --seed 21 --trials 20
\`\`\`

Generated artifacts in artifacts/pvsnp: JSON report, append-only hash-chained JSONL evidence, Mermaid flowchart source, and SVG evidence chart. Hash chaining is tamper-evident, not immutable; anchor the trusted head hash externally for stronger auditability.

The module is experimental. It does not solve the general P-versus-NP question. The Clay Mathematics Institute lists it as unsolved: https://www.claymath.org/millennium/p-vs-np/
