# Building Verifiable AI Agents on Ethereum (ERC-8004 & On-Chain Oracles)

Starter repository for **Definance Lab — Course 10** (*Building Verifiable AI Agents on Ethereum*).

## Canonical Testnet Registry Addresses (CREATE2)

All official ERC-8004 singleton registries share deterministic addresses across **Ethereum Sepolia** (`11155111`) and **Base Sepolia** (`84532`):

| Contract | Address |
| :--- | :--- |
| **IdentityRegistry** | `0x8004A818BFB912233c491871b3d84c89A494BD9e` |
| **ReputationRegistry** | `0x8004B663056A597Dffe9eCcC1965A193B7388713` |
| **ValidationRegistry** | `0x8004Cb1BF31DAf7788923b405b754f57acEB4272` |

### RPC Endpoints & Explorers
* **Ethereum Sepolia:** `https://rpc.sepolia.org` | Chain ID: `11155111`
* **Base Sepolia:** `https://sepolia.base.org` | Chain ID: `84532` | Explorer: `https://sepolia.basescan.org`
* **ERC-8004 Agent Explorer:** `https://8004scan.io`

## Repository Structure

```text
.
├── README.md
├── lesson-01/
│   └── README.md                # Foundry cast CLI commands
├── lesson-02/
│   ├── agent-card.json          # Sample ERC-8004 agent registration card
│   └── resolve_agent.py         # Python web3.py URI & metadata resolver
└── lesson-03/
    └── aggregate_reputation.py  # Reputation aggregation & Sybil-filter script
```

## Quick Setup

```bash
# Install Python dependencies
pip install web3 requests

# (Optional) Install Foundry for Lesson 1 cast commands
curl -L https://foundry.paradigm.xyz | bash
foundryup
```
