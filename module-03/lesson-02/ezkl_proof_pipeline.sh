#!/usr/bin/env bash
set -euo pipefail

MODEL="model.onnx"
INPUT="input.json"

echo "1. Generating EZKL circuit settings..."
ezkl gen-settings -M "$MODEL" -O settings.json

echo "2. Compiling ONNX model into ZK-SNARK circuit..."
ezkl compile-circuit -M "$MODEL" -S settings.json --compiled-circuit model.compiled

echo "3. Fetching SRS (local/devnet) and running setup..."
ezkl get-srs -S settings.json
ezkl setup -M model.compiled --srs-path ~/.ezkl/srs/kzg.srs --vk-path vk.key --pk-path pk.key

echo "4. Generating witness and proof..."
ezkl gen-witness -D "$INPUT" -M model.compiled -O witness.json
ezkl prove --witness witness.json -M model.compiled --pk-path pk.key --proof-path proof.json

echo "5. Verifying proof locally..."
ezkl verify --proof-path proof.json --settings-path settings.json --vk-path vk.key

echo "6. Exporting Solidity verifier contract (Verifier.sol)..."
ezkl create-evm-verifier --srs-path ~/.ezkl/srs/kzg.srs --vk-path vk.key --settings-path settings.json --sol-code-path Verifier.sol

echo "Done! Deploy Verifier.sol to Sepolia and verify proof.json via verifyProof()."
