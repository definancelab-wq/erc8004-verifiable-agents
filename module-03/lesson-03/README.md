# Module 3, Lesson 3 — TEE Attestations & Verifiable Oracle Pipelines

This directory contains the Solidity attestation verifier, custom verifiable risk oracle, and freshness test suite referenced in **TEE Attestations & Verifiable Oracle Pipelines**.

## Files
- `TEEAttestationVerifier.sol` — Verifies a signed enclave quote and checks that the bound claims (prompt hash, authenticated market-data hash, container measurement, and risk score) match the declared execution context.
- `VerifiableRiskOracle.sol` — Stores the attested risk score alongside its timestamp and enforces a configurable stale-heartbeat window before downstream DeFi lending or RWA vault contracts can consume it.
- `test_oracle_freshness.py` — Lightweight check demonstrating integrity and stale-heartbeat rejection logic.
