"""
Lightweight sanity test for oracle integrity and stale-heartbeat enforcement.
"""
import time


def get_fresh_risk_score(
    score: int,
    updated_at: int,
    now: int,
    max_heartbeat_age: int,
    attestation_valid: bool,
) -> int:
    if not attestation_valid:
        raise ValueError("UnverifiedAttestation: quote signature or measurement failed")
    if now > updated_at + max_heartbeat_age:
        raise ValueError(
            f"StaleOracleScore: updated_at={updated_at}, now={now}, max_age={max_heartbeat_age}"
        )
    return score


if __name__ == "__main__":
    now = int(time.time())
    max_age = 3600  # 1 hour heartbeat

    # 1. Valid and fresh -> accepted
    assert get_fresh_risk_score(72, now - 300, now, max_age, True) == 72
    print("PASS: fresh + valid attestation accepted")

    # 2. Valid signature, stale timestamp -> rejected
    try:
        get_fresh_risk_score(72, now - 7200, now, max_age, True)
        raise AssertionError("Expected StaleOracleScore")
    except ValueError as e:
        print(f"PASS: rejected stale score ({e})")

    # 3. Fresh timestamp, invalid attestation -> rejected
    try:
        get_fresh_risk_score(72, now - 60, now, max_age, False)
        raise AssertionError("Expected UnverifiedAttestation")
    except ValueError as e:
        print(f"PASS: rejected unverified score ({e})")
