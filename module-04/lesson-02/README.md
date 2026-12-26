# Module 4, Lesson 2 — Circuit Breakers, Timelocks & Foundry Fuzz Suite

This folder contains a reference Solidity `CircuitBreaker` contract and a Foundry fuzz-testing suite (`RiskMonitor.t.sol`) that verifies two core invariants:

1. **Evidence Gate:** `pause()` only succeeds when backed by valid zkML/TEE verification evidence (invalid or unverified alerts must revert).
2. **Human Override:** Authorized multi-signature owners retain the ability to `veto()` or `unpause()` even when automated pause conditions are active.

## Directory Structure

```text
module-04/lesson-02/
├── README.md
├── contracts/
│   └── CircuitBreaker.sol      # pause(), rate-limited withdrawal queue, timelocked multi-sig veto
└── test/
    └── RiskMonitor.t.sol       # Foundry fuzz tests for evidence & override invariants
```

## Quickstart (No Wallet or Testnet ETH Required)

With [Foundry](https://book.getfoundry.sh/) installed, run the fuzz suite locally:

```bash
cd module-04/lesson-02
forge init --no-commit --force
forge test -vv
```

Running `forge test` executes inside Foundry's local in-memory EVM, so you do **not** need a wallet, private key, or Sepolia testnet ETH.
