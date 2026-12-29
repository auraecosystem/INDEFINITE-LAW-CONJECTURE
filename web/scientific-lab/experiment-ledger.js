const STORAGE_KEY = "aura.scientific-lab.experiments.v1";
const MAX_RECORDS = 100;

export function saveEngineRun({ request, response, elapsedMs }) {
  if (!request || !response) return null;
  const createdAt = new Date().toISOString();
  const record = {
    schema: "aura.experiment/1.0.0",
    record_id: response.request_id || (crypto.randomUUID ? crypto.randomUUID() : `aura-${Date.now()}`),
    created_at: createdAt,
    classification: "exploratory",
    experiment: {
      title: `${request.type || "Scientific"} engine run`,
      domain: request.type || "other",
      question: "Automatically captured execution. Add the research question and hypothesis before treating this as a research record.",
      method: request.operation || request.type || null,
      code_or_model_version: null,
      inputs: request,
      environment: {
        client: navigator.userAgent,
        page: location.href,
        backend: "Aura Scientific Lab WebSocket",
      },
      observed_result: response.type === "error" ? { error: response.error || "Unknown engine error" } : response.result,
      runtime_ms: Number.isFinite(response.runtime_ms) ? response.runtime_ms : elapsedMs,
      random_seed: Number.isInteger(request.seed) ? request.seed : null,
      validation: {
        status: "not_checked",
        details: "Automatically captured only; no independent validation was performed.",
      },
      limitations: response.type === "error" ? "Execution failed. Inspect the error and input before retrying." : "Automatic capture is not independent verification. Add source revision, package versions, raw artifacts and validation evidence manually.",
    },
    integrity: {
      capture: "Automatically captured from a successful or failed WebSocket engine response.",
      reproducibility_claim: "Record only; independent reproduction is not implied.",
      scientific_status: "Unverified until independently reviewed.",
    },
  };

  try {
    const previous = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    const records = Array.isArray(previous) ? previous : [];
    records.unshift(record);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(records.slice(0, MAX_RECORDS)));
    return record;
  } catch (error) {
    console.warn("Could not persist the local experiment record:", error);
    return null;
  }
}

export function getEngineRuns() {
  try {
    const records = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    return Array.isArray(records) ? records : [];
  } catch {
    return [];
  }
}

export function clearEngineRuns() {
  localStorage.removeItem(STORAGE_KEY);
}
