"""
Lesson 2: Resolve an ERC-8004 Agent Identity NFT and inspect its agent-card.json.
Requires: pip install web3 requests
"""

import json
import sys
import requests
from web3 import Web3

# Canonical ERC-8004 IdentityRegistry on Ethereum Sepolia & Base Sepolia
IDENTITY_REGISTRY_ADDRESS = "0x8004A818BFB912233c491871b3d84c89A494BD9e"
RPC_URL = "https://sepolia.base.org"  # or https://rpc.sepolia.org

IDENTITY_ABI = [
    {
        "inputs": [{"internalType": "uint256", "name": "tokenId", "type": "uint256"}],
        "name": "tokenURI",
        "outputs": [{"internalType": "string", "name": "", "type": "string"}],
        "stateMutability": "view",
        "type": "function",
    },
    {
        "inputs": [{"internalType": "uint256", "name": "agentId", "type": "uint256"}],
        "name": "getAgentWallet",
        "outputs": [{"internalType": "address", "name": "", "type": "address"}],
        "stateMutability": "view",
        "type": "function",
    },
]


def normalize_uri(uri: str) -> str:
    if uri.startswith("ipfs://"):
        return f"https://ipfs.io/ipfs/{uri[len('ipfs://'):]}"
    return uri


def resolve_agent(agent_token_id: int) -> None:
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    registry = w3.eth.contract(
        address=Web3.to_checksum_address(IDENTITY_REGISTRY_ADDRESS),
        abi=IDENTITY_ABI,
    )

    token_uri = registry.functions.tokenURI(agent_token_id).call()
    onchain_wallet = registry.functions.getAgentWallet(agent_token_id).call()

    print(f"Token ID:       {agent_token_id}")
    print(f"tokenURI:       {token_uri}")
    print(f"On-chain Wallet:{onchain_wallet}")

    fetch_url = normalize_uri(token_uri)
    if fetch_url.startswith("http"):
        resp = requests.get(fetch_url, timeout=10)
        resp.raise_for_status()
        card = resp.json()
        print("\nResolved Agent Card:")
        print(json.dumps(card, indent=2))
    else:
        print("\nURI is not an HTTP/IPFS link; inspect manually.")


if __name__ == "__main__":
    token_id = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    resolve_agent(token_id)
