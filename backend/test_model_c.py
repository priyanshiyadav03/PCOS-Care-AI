import torch
from pathlib import Path
from services.model_c_service import (
    load_model,
    preprocess_image
)

model = load_model()
model.eval()

inputs = {
    "Random Input 1": torch.randn(1, 3, 224, 224),
    "Random Input 2": torch.randn(1, 3, 224, 224),
    "Black Image": torch.zeros(1, 3, 224, 224),
    "White Image": torch.ones(1, 3, 224, 224)
}

image_path = Path("test_ultrasound.jpg")

if image_path.exists():
    _, image_tensor = preprocess_image(
        image_path.read_bytes()
    )

    inputs["Actual Ultrasound"] = image_tensor

print("\n===== MODEL C DIAGNOSTIC TEST =====\n")

with torch.no_grad():
    for name, tensor in inputs.items():

        output = model(tensor)
        probability = torch.sigmoid(output).item()

        print(f"{name}")
        print(f"Logit: {output.item():.10f}")
        print(f"Score: {probability:.10f}")
        print(f"Input Mean: {tensor.mean().item():.6f}")
        print("-" * 40)