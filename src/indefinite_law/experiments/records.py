"""Portable experiment records for successful Scientific Lab engine runs."""
from __future__ import annotations

from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
import platform
import uuid
from collections.abc import Mapping
from typing import Any


SCHEMA = "aura.experiment/1.0.0"


def build_engine_record(request: Mapping, response: Any, *, runtime_ms: float) -> dict:
    """Build a ledger-compatible record; creation does not imply independent validation."""
    domain = str(request.get("type", "computation"))
    labels = {
        "math": "Symbolic mathematics",
        "equations": "Symbolic mathematics",
        "physics": "Physics model",
        "chemistry": "Chemistry model",
        "quantum": "Quantum simulation",
    }
    try:
        package_version = version("indefinite-law")
    except PackageNotFoundError:
        package_version = "source-checkout"
    observed_result = dict(response) if isinstance(response, Mapping) else {"value": response}
    record = {
        "schema": SCHEMA,
        "record_id": str(uuid.uuid4()),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "classification": "exploratory",
        "experiment": {
            "title": f"Scientific Lab {domain} run",
            "domain": labels.get(domain, domain),
            "question": f"What output does the Scientific Lab {domain} engine produce for the recorded input?",
            "method": f"FastAPI WebSocket dispatch: {domain}",
            "code_or_model_version": package_version,
            "inputs": dict(request),
            "environment": {
                "python": platform.python_version(),
                "implementation": platform.python_implementation(),
                "platform": platform.platform(),
            },
            "observed_result": observed_result,
            "runtime_ms": max(0.0, float(runtime_ms)),
            "random_seed": request.get("seed"),
            "validation": {
                "status": "not_checked",
                "details": "Automatically captured engine output; no independent validation was performed.",
            },
            "limitations": (
                "A generated record documents the request and observed engine response. "
                "It is not a correctness certificate, independent reproduction, or proof "
                "of scientific validity. Quantum results from this engine are classical "
                "statevector simulations, not quantum-hardware measurements."
            ),
        },
        "integrity": {
            "reproducibility_claim": "Record only; independent reproduction is not implied.",
            "scientific_status": "Unverified until independently checked.",
        },
    }
    return record
