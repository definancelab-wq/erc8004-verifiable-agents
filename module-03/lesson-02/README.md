# Module 3, Lesson 2 — Hands-On zkML Inference Verification with EZKL

This directory contains the lightweight credit-default classifier, ONNX export workflow, and EZKL proof pipeline referenced in **Hands-On zkML Inference Verification with EZKL**.

## Files
- `train_classifier.py` — Trains a compact credit-default classifier with an explicit ordered feature vector (`[fico, dti, cltv, delinquency_rate]`) and exports `model.onnx`.
- `model.onnx` — Generated fixed inference graph (created when you run `train_classifier.py`).
- `ezkl_proof_pipeline.sh` — Runs the EZKL settings, compilation, witness generation, proof creation, and Solidity verifier export (`Verifier.sol`).
- `Verifier.sol` — Auto-generated Solidity verifier contract exposing `verifyProof()` (created by `ezkl create-evm-verifier`).

## Quickstart
```bash
# 1. Install dependencies
pip install torch onnx onnxruntime ezkl

# 2. Train the compact classifier and export model.onnx
python train_classifier.py

# 3. Compile the circuit, generate a proof, and export Verifier.sol
chmod +x ezkl_proof_pipeline.sh
./ezkl_proof_pipeline.sh
```

## On-Chain Verification (Sepolia)
1. Deploy the generated `Verifier.sol` contract to Ethereum Sepolia.
2. Submit the proof and public inputs from `proof.json` to `verifyProof()`.
3. Confirm `verifyProof()` returns `true` before allowing a downstream smart contract action to proceed.
