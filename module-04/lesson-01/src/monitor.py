"""Reproducible Python loan-tape monitoring pass with SHA-256 input hashing."""

import hashlib
import json
from pathlib import Path
from typing import Dict, Any

from risk_scoring import evaluate_thresholds


def load_schema(schema_path: Path) -> Dict[str, Any]:
    with schema_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def normalize_record(raw: Dict[str, Any], schema: Dict[str, Any]) -> Dict[str, Any]:
    """Coerce numeric values deterministically and reject missing or out-of-range fields."""
    normalized: Dict[str, Any] = {}
    for field, rule in schema["fields"].items():
        if field not in raw:
            raise ValueError(f"Missing required field: {field}")

        value = raw[field]
        if rule["type"] == "int":
            coerced = int(value)
        elif rule["type"] == "float":
            coerced = round(float(value), 4)
        else:
            raise ValueError(f"Unsupported field type for {field}: {rule['type']}")

        if coerced < rule["min"] or coerced > rule["max"]:
            raise ValueError(
                f"Field '{field}' value {coerced} out of bounds [{rule['min']}, {rule['max']}]"
            )
        normalized[field] = coerced
    return normalized


def compute_input_hash(normalized: Dict[str, Any]) -> str:
    """Serialize normalized observations canonically and return a SHA-256 hex digest."""
    canonical = json.dumps(normalized, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "0x" + hashlib.sha256(canonical).hexdigest()


def run_monitoring_pass(raw_record: Dict[str, Any], schema_path: Path) -> Dict[str, Any]:
    schema = load_schema(schema_path)
    normalized = normalize_record(raw_record, schema)
    input_hash = compute_input_hash(normalized)
    assessment = evaluate_thresholds(normalized, schema)

    return {
        "schema_version": schema["schema_version"],
        "input_hash": input_hash,
        "normalized_observations": normalized,
        "assessment": assessment,
        "note": (
            "Informational alerts notify operators only. Pause-level conditions require "
            "a valid zkML proof or TEE attestation before invoking on-chain pause()."
        ),
    }


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent
    schema_file = base_dir / "loan_tape_schema.json"

    # Example mock mortgage-vault loan-tape snapshot
    sample_observation = {
        "fico": 720,
        "dti_pct": 33.0,
        "cltv_pct": 76.0,
        "delinquency_rate_pct": 2.5,
        "utilization_pct": 93.0,   # Breaches > 90% pause-level threshold
        "health_factor": 1.65,
        "oracle_freshness_min": 20,
    }

    evidence_package = run_monitoring_pass(sample_observation, schema_file)
    print(json.dumps(evidence_package, indent=2))
