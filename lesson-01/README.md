# Lesson 1: Inspect an On-Chain ERC-8004 Agent Record

Use Foundry's `cast` CLI to read an agent's registration URI directly from the canonical ERC-8004 `IdentityRegistry` on Ethereum Sepolia or Base Sepolia.

## 1. Query `tokenURI(uint256)`

Replace `<AGENT_TOKEN_ID>` with a live token ID from [8004scan.io](https://8004scan.io):

```bash
# Ethereum Sepolia
cast call 0x8004A818BFB912233c491871b3d84c89A494BD9e \
  "tokenURI(uint256)(string)" <AGENT_TOKEN_ID> \
  --rpc-url https://rpc.sepolia.org

# Base Sepolia
cast call 0x8004A818BFB912233c491871b3d84c89A494BD9e \
  "tokenURI(uint256)(string)" <AGENT_TOKEN_ID> \
  --rpc-url https://sepolia.base.org
```

## 2. Fetch and Inspect `agent-card.json`

Replace `<RESOLVED_URI>` with the HTTPS URL or IPFS gateway URL returned by Step 1:

```bash
curl -s <RESOLVED_URI> | jq .
```

## What to Expect
* Step 1 returns the agent's registered pointer—typically a web URL ending in `/.well-known/agent-card.json` or an immutable link such as `ipfs://...`.
* Step 2 prints the structured JSON card containing declared capabilities, service endpoints (`mcp`, `a2a`, `web`), `agentWallet`, and optional `supportedTrust` models.
