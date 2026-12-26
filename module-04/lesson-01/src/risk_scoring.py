"""Threshold evaluation and alert classification logic for the loan-tape monitor."""

from typing import Dict, Any, List


def evaluate_thresholds(normalized: Dict[str, Any], schema: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate normalized observations against declared informational and pause thresholds."""
    field_rules = schema["fields"]
    breaches: List[Dict[str, Any]] = []
    highest_severity = 0  # 0 = No alert, 1 = Informational alert, 2 = Pause-level condition

    for field, rule in field_rules.items():
        value = normalized[field]
        severity = 0
        triggered_rule = None

        if "pause_lt" in rule and value < rule["pause_lt"]:
            severity = 2
            triggered_rule = f"< {rule['pause_lt']} (pause-level)"
        elif "informational_lt" in rule and value < rule["informational_lt"]:
            severity = 1
            triggered_rule = f"< {rule['informational_lt']} (informational)"
        elif "pause_gt" in rule and value > rule["pause_gt"]:
            severity = 2
            triggered_rule = f"> {rule['pause_gt']} (pause-level)"
        elif "informational_gt" in rule and value > rule["informational_gt"]:
            severity = 1
            triggered_rule = f"> {rule['informational_gt']} (informational)"

        if severity > 0:
            highest_severity = max(highest_severity, severity)
            breaches.append({
                "field": field,
                "observed_value": value,
                "threshold": triggered_rule,
                "severity_level": severity,
                "classification": classify_severity(severity)
            })

    return {
        "severity_level": highest_severity,
        "classification": classify_severity(highest_severity),
        "eligible_for_automated_pause": highest_severity == 2,
        "breaches": breaches
    }


def classify_severity(level: int) -> str:
    if level == 2:
        return "Pause-level condition"
    if level == 1:
        return "Informational alert"
    return "No alert"
