export function mountSatLab() {
  const column = document.querySelector(".lab-column");
  if (!column || document.querySelector("#sat-lab")) return;
  const card = document.createElement("section");
  card.id = "sat-lab";
  card.className = "lab-card math-card";
  card.innerHTML = `
    <div class="card-top"><span class="card-index">LAB / 03</span><span class="tiny-label">CERTIFICATE CHECKED</span></div>
    <p class="card-kicker">BOOLEAN SATISFIABILITY</p>
    <h2>Explore a<br><em>CNF instance.</em></h2>
    <p class="card-description">Run bounded DPLL, adaptive DPLL or CDCL against strict DIMACS CNF. SAT witnesses and UNSAT certificates are checked before the result is returned.</p>
    <label class="field-label" for="sat-solver">Solver</label>
    <select id="sat-solver"><option value="adaptive">Adaptive DPLL</option><option value="dpll">Deterministic DPLL</option><option value="cdcl">CDCL</option></select>
    <label class="field-label" for="sat-seed">Random seed (adaptive)</label>
    <input id="sat-seed" type="number" value="7" step="1">
    <label class="field-label" for="sat-limit">Decision / node limit</label>
    <input id="sat-limit" type="number" value="10000" min="1" max="100000" step="1">
    <label class="field-label" for="sat-dimacs">DIMACS CNF</label>
    <textarea id="sat-dimacs" spellcheck="false" rows="7">c Example: x1 AND (not x1 OR x2)
p cnf 2 2
1 0
-1 2 0</textarea>
    <button id="run-sat" class="button button-dark full-button" type="button">Solve CNF ↗</button>
    <pre id="sat-result" class="math-result" aria-live="polite">Waiting for a CNF instance…</pre>
    <p class="hint">UNKNOWN means the configured resource limit was reached. It is never treated as UNSAT.</p>`;
  const quantumCard = column.querySelector(".quantum-card");
  if (quantumCard?.nextSibling) column.insertBefore(card, quantumCard.nextSibling);
  else column.append(card);
  const output = card.querySelector("#sat-result");
  card.querySelector("#run-sat").addEventListener("click", () => {
    const dimacs = card.querySelector("#sat-dimacs").value;
    const seed = Number(card.querySelector("#sat-seed").value);
    const nodeLimit = Number(card.querySelector("#sat-limit").value);
    if (!dimacs.trim()) { output.textContent = "Enter a DIMACS CNF instance."; return; }
    if (!Number.isInteger(seed) || !Number.isInteger(nodeLimit) || nodeLimit < 1 || nodeLimit > 100000) {
      output.textContent = "Seed must be an integer and the decision/node limit must be between 1 and 100000.";
      return;
    }
    output.textContent = "Solving and checking the returned certificate…";
    document.dispatchEvent(new CustomEvent("aura:engine-request", {
      detail: { type: "sat", dimacs, solver: card.querySelector("#sat-solver").value, seed, node_limit: nodeLimit }
    }));
  });
  document.addEventListener("aura:engine-response", event => {
    const response = event.detail || {};
    if (response.type !== "sat" && response.request_type !== "sat") return;
    if (response.type === "error") { output.textContent = "ENGINE ERROR\n" + (response.error || "Unknown error"); return; }
    const result = response.result || {};
    output.textContent = [
      "STATUS: " + (result.status || "UNKNOWN"),
      "SOLVER: " + (result.solver || "unknown"),
      "CERTIFICATE VERIFIED IN-PROCESS: " + String(Boolean(result.certificate_verified)),
      "CERTIFICATE TYPE: " + (result.certificate_type || "none"),
      "RUNTIME: " + (response.runtime_ms ?? "not reported") + " ms",
      "ASSIGNMENT: " + (result.assignment ? JSON.stringify(result.assignment) : "none"),
      "STATISTICS: " + JSON.stringify(result.stats || {}),
      result.reason ? "REASON: " + result.reason : "",
      result.proof ? "CERTIFICATE:\n" + JSON.stringify(result.proof) : ""
    ].filter(Boolean).join("\n");
  });
}
