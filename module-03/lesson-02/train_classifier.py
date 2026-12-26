"""
Lightweight Credit-Default Classifier -> ONNX Export
Ordered feature vector: [fico_norm, dti_norm, cltv_norm, delinquency_norm]
"""
import json
import torch
import torch.nn as nn
import onnxruntime as ort
import numpy as np


class CreditDefaultClassifier(nn.Module):
    def __init__(self) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(4, 8),
            nn.ReLU(),
            nn.Linear(8, 1),
            nn.Sigmoid(),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


def main() -> None:
    torch.manual_seed(42)

    # Synthetic loan-tape samples: [fico/850, dti, cltv, delinquency_rate]
    X = torch.tensor([
        [720 / 850, 0.28, 0.65, 0.01],
        [690 / 850, 0.32, 0.74, 0.03],
        [580 / 850, 0.48, 0.92, 0.12],
        [540 / 850, 0.55, 0.96, 0.18],
    ], dtype=torch.float32)
    y = torch.tensor([[0.0], [0.0], [1.0], [1.0]], dtype=torch.float32)

    model = CreditDefaultClassifier()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.05)
    loss_fn = nn.BCELoss()

    for _ in range(250):
        optimizer.zero_grad()
        loss = loss_fn(model(X), y)
        loss.backward()
        optimizer.step()

    model.eval()
    sample_input = torch.tensor([[690 / 850, 0.32, 0.74, 0.03]], dtype=torch.float32)

    with torch.no_grad():
        py_output = model(sample_input).item()

    # Export fixed inference graph to ONNX
    onnx_path = "model.onnx"
    torch.onnx.export(
        model,
        sample_input,
        onnx_path,
        input_names=["risk_features"],
        output_names=["default_probability"],
        opset_version=13,
    )

    # Save representative input for EZKL witness generation
    with open("input.json", "w", encoding="utf-8") as f:
        json.dump({"input_data": sample_input.tolist()}, f, indent=2)

    # Sanity-check parity between PyTorch and ONNX Runtime
    session = ort.InferenceSession(onnx_path)
    onnx_output = float(
        session.run(None, {"risk_features": sample_input.numpy()})[0][0][0]
    )

    print(f"PyTorch output: {py_output:.6f}")
    print(f"ONNX output:    {onnx_output:.6f}")
    assert np.isclose(py_output, onnx_output, atol=1e-5), "ONNX parity mismatch!"
    print("Exported model.onnx and input.json successfully.")


if __name__ == "__main__":
    main()
