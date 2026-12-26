# Module 4, Lesson 1 — Autonomous DeFi & RWA Loan-Tape Risk Monitor

This lesson demonstrates a reproducible Python risk-monitoring pass over a mock mortgage-vault loan tape. It normalizes raw observations against an explicit schema, evaluates declared threshold rules, classifies alerts, and generates a deterministic SHA-256 input hash for auditability.

## Directory Structure

```text
module-04/lesson-01/
├── README.md
└── src/
    ├── loan_tape_schema.json   # Explicit field schema & threshold rules
    ├── risk_scoring.py         # Threshold evaluation & alert classification
    └── monitor.py              # Ingestion, normalization, hashing & CLI runner
```

## Quickstart

Requires Python 3.9+ (no external packages required).

```bash
cd module-04/lesson-01
python3 src/monitor.py
```

The script will:
1. Load the sample mock loan-tape observation (`src/loan_tape_schema.json` defines expected types and bounds).
2. Normalize all numeric fields deterministically.
3. Compute a canonical SHA-256 hash of the normalized payload (`input_hash`).
4. Evaluate each signal against informational and pause-level thresholds.
5. Print a JSON evidence package separating informational alerts from pause-level conditions.
