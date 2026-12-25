"""
Lesson 3: Aggregate ERC-8004 Reputation Registry signals with reviewer filtering.
"""

from typing import Dict, Iterable, List, Set


def aggregate_reputation(
    events: Iterable[Dict],
    trusted_reviewers: Set[str],
    required_tag: str = "successRate",
) -> float:
    """
    Computes the mean normalized score for a given tag after:
    1. Filtering out untrusted / Sybil reviewers.
    2. Excluding records missing valueDecimals (never guess scale).
    """
    valid_scores: List[float] = []
    trusted_lower = {addr.lower() for addr in trusted_reviewers}

    for ev in events:
        if ev.get("tag") != required_tag:
            continue
        if ev.get("reviewer", "").lower() not in trusted_lower:
            continue
        decimals = ev.get("valueDecimals")
        if decimals is None:
            continue

        normalized = ev["value"] / (10 ** decimals)
        valid_scores.append(normalized)

    return sum(valid_scores) / len(valid_scores) if valid_scores else 0.0


if __name__ == "__main__":
    sample_events = [
        {"reviewer": "0xAlice", "tag": "successRate", "value": 9850, "valueDecimals": 2},
        {"reviewer": "0xBob", "tag": "successRate", "value": 9700, "valueDecimals": 2},
        # Sybil / self-dealing reviewer (filtered out)
        {"reviewer": "0xSybil", "tag": "successRate", "value": 10000, "valueDecimals": 2},
        # Unscaled record missing valueDecimals (excluded)
        {"reviewer": "0xAlice", "tag": "successRate", "value": 99, "valueDecimals": None},
    ]
    trusted = {"0xAlice", "0xBob"}
    score = aggregate_reputation(sample_events, trusted, required_tag="successRate")
    print(f"Filtered aggregate successRate: {score:.2f}%")
