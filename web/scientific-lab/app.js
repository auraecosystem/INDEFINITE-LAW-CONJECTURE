const params = new URLSearchParams(location.search);
const engineUrl = params.get("engine") || `${location.protocol === "https:" ? "wss:" : "ws:"}//${location.hostname || "127.0.0.1"}:8765/ws`;
const statusEl = document.querySelector("#connection");
const teacherEl = document.querySelector("#teacher-output");
const gateListEl = document.querySelector("#gate-list");
const resultEl = document.querySelector("#quantum-result");
const gates = [];
let socket;
let reconnectTimer;
let reconnectDelay = 1200;\nconst RECORDS_KEY = "aura.experiment.records.v1";\nconst experimentRecords = loadExperimentRecords();\nfunction loadExperimentRecords() {\n  try { const value = JSON.parse(localStorage.getItem(RECORDS_KEY) || "[]"); return Array.isArray(value) ? value : []; }\n  catch { return []; }\n}\nfunction saveExperimentRecord(record) {\n  if (!record || record.schema !== "aura.experiment/1.0.0") return;\n  experimentRecords.push(record);\n  try { localStorage.setItem(RECORDS_KEY, JSON.stringify(experimentRecords)); }\n  catch { teacherEl.textContent = "Run completed, but local record storage is full or unavailable. Export existing records before continuing."; }\n  updateRecordCount();\n}\nfunction updateRecordCount() {\n  const count = document.querySelector("#record-count");\n  if (count) count.textContent = `${experimentRecords.length} run record(s) stored in this browser`;\n}\nfunction exportExperimentRecords() {\n  const blob = new Blob([JSON.stringify({ schema: "aura.experiment.collection/1.0.0", records: experimentRecords }, null, 2) + "\\n"], { type: "application/json" });\n  const url = URL.createObjectURL(blob); const anchor = document.createElement("a");\n  anchor.href = url; anchor.download = "aura-scientific-lab-records.json"; anchor.click(); URL.revokeObjectURL(url);\n}

function setStatus(label, connected = false) {
  statusEl.textContent = label;
  statusEl.classList.toggle("connected", connected);
}
function connect() {
  clearTimeout(reconnectTimer);
  try { socket = new WebSocket(engineUrl); }
  catch { setStatus("Engine unavailable"); scheduleReconnect(); return; }
  socket.addEventListener("open", () => { reconnectDelay = 1200; setStatus("Engine connected", true); });
  socket.addEventListener("close", () => { setStatus("Engine offline"); scheduleReconnect(); });
  socket.addEventListener("error", () => setStatus("Connection error"));
  socket.addEventListener("message", event => {
    let message;
    try { message = JSON.parse(event.data); }
    catch { teacherEl.textContent = "The local engine returned an unreadable response."; return; }
    if (message.type === "error") {
      teacherEl.textContent = message.error || "The engine rejected this request.";
      if (message.request_type === "quantum") resultEl.textContent = message.error || "Simulation failed.";
      return;
    }
    if (message.experiment_record) saveExperimentRecord(message.experiment_record);\n    if (message.type === "quantum") renderQuantum(message.result);
    if (message.type === "math") document.querySelector("#math-result").textContent = String(message.result);
    renderTeacher(message.teacher);
  });
}
function scheduleReconnect() {
  reconnectTimer = setTimeout(connect, reconnectDelay);
  reconnectDelay = Math.min(reconnectDelay * 1.6, 10000);
}
function send(payload) {
  if (!socket || socket.readyState !== WebSocket.OPEN) {
    teacherEl.textContent = "The local engine is offline. Start the FastAPI service, then retry.";
    return false;
  }
  socket.send(JSON.stringify(payload));
  return true;
}
function renderTeacher(teacher = {}) {
  const lines = [teacher.explanation, teacher.result_interpretation, teacher.next_step, teacher.limitations].filter(Boolean);
  teacherEl.textContent = lines.join("\n\n") || "Calculation complete. Check the assumptions and validate independently.";
}
function selectedQubits() { return Number(document.querySelector("#qubits").value); }
function updateTargets() {
  const target = document.querySelector("#target");
  const current = Number(target.value);
  target.replaceChildren();
  for (let i = 0; i < selectedQubits(); i++) {
    const option = document.createElement("option");
    option.value = String(i);
    option.textContent = `Qubit ${i}`;
    target.append(option);
  }
  target.value = String(Math.min(current, selectedQubits() - 1));
  document.querySelector("#add-cnot").disabled = selectedQubits() < 2;
}
function renderGates() {
  gateListEl.replaceChildren();
  if (!gates.length) {
    const empty = document.createElement("span");
    empty.className = "empty-gates";
    empty.textContent = "No gates yet · initial |0…0⟩ state";
    gateListEl.append(empty);
    return;
  }
  gates.forEach((gate, index) => {
    const chip = document.createElement("span");
    chip.className = "gate-chip";
    chip.append(document.createTextNode(gate.name === "CNOT" ? `CNOT ${gate.control}→${gate.target}` : `${gate.name} · q${gate.qubit}`));
    const remove = document.createElement("button");
    remove.type = "button";
    remove.setAttribute("aria-label", `Remove gate ${index + 1}`);
    remove.textContent = "×";
    remove.addEventListener("click", () => { gates.splice(index, 1); renderGates(); });
    chip.append(remove);
    gateListEl.append(chip);
  });
}
function renderQuantum(result = {}) {
  resultEl.replaceChildren();
  const heading = document.createElement("div");
  heading.className = "result-heading";
  heading.textContent = `STATEVECTOR · ${result.num_qubits} QUBIT(S)`;
  resultEl.append(heading);
  (result.amplitudes || []).forEach((amplitude, index) => {
    const line = document.createElement("div");
    line.className = "state-line";
    const re = Number(amplitude[0]).toFixed(3);
    const im = Number(amplitude[1]).toFixed(3);
    line.textContent = `|${index.toString(2).padStart(result.num_qubits, "0")}⟩  ${re} ${Number(im) < 0 ? "−" : "+"} ${Math.abs(Number(im)).toFixed(3)}i`;
    resultEl.append(line);
  });
  const divider = document.createElement("div");
  divider.className = "result-heading";
  divider.style.marginTop = "14px";
  divider.textContent = "MEASUREMENT PROBABILITIES";
  resultEl.append(divider);
  (result.probabilities || []).forEach((probability, index) => {
    const row = document.createElement("div");
    row.className = "prob-row";
    const label = document.createElement("span");
    label.textContent = `|${index.toString(2).padStart(result.num_qubits, "0")}⟩`;
    const track = document.createElement("div");
    track.className = "prob-track";
    const fill = document.createElement("span");
    fill.style.width = `${Math.max(0, Math.min(100, probability * 100))}%`;
    track.append(fill);
    const value = document.createElement("span");
    value.textContent = `${(probability * 100).toFixed(1)}%`;
    row.append(label, track, value);
    resultEl.append(row);
  });
  if (result.measurement) {
    const note = document.createElement("div");
    note.className = "measure-note";
    note.textContent = `Sampled outcome: |${result.measurement.outcome}⟩. The simulator returns the pre-measurement distribution and collapsed state.`;
    resultEl.append(note);
  }
}
document.querySelector("#qubits").addEventListener("change", () => {
  updateTargets();
  gates.splice(0);
  renderGates();
  resultEl.textContent = "Qubit count changed. Add gates and run a new simulation.";
});
document.querySelector("#add-gate").addEventListener("click", () => {
  gates.push({ name: document.querySelector("#gate").value, qubit: Number(document.querySelector("#target").value) });
  renderGates();
});
document.querySelector("#add-cnot").addEventListener("click", () => {
  if (selectedQubits() < 2) return;
  const target = Number(document.querySelector("#target").value);
  const control = target === 0 ? 1 : 0;
  gates.push({ name: "CNOT", control, target });
  renderGates();
});
document.querySelector("#run-circuit").addEventListener("click", () => {
  resultEl.textContent = "Running classical statevector simulation…";
  send({ type: "quantum", num_qubits: selectedQubits(), gates: [...gates], measure: document.querySelector("#measure").checked });
});
document.querySelector("#reset-circuit").addEventListener("click", () => {
  gates.splice(0);
  renderGates();
  resultEl.textContent = "Circuit reset to the |0…0⟩ initial state.";
});
document.querySelector("#run-math").addEventListener("click", () => {
  const expression = document.querySelector("#expression").value.trim();
  if (!expression) { document.querySelector("#math-result").textContent = "Enter an expression first."; return; }
  document.querySelector("#math-result").textContent = "Evaluating…";
  send({ type: "math", expression });
});
document.querySelector("#expression").addEventListener("keydown", event => {
  if (event.key === "Enter") document.querySelector("#run-math").click();
});
document.querySelector("#export-records")?.addEventListener("click", exportExperimentRecords);
updateRecordCount();
updateTargets();
renderGates();
connect();