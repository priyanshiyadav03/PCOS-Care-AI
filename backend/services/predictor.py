import math
from pathlib import Path

import torch
from PIL import Image
from torchvision import transforms
from services.altrasoundModel import PCOSUltrasoundModel



image_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor()
])


def logit_to_prob(output):

    if isinstance(output, torch.Tensor):
        logit = output.detach().squeeze().item()
    else:
        logit = float(output)

    if logit >= 0:
        z = math.exp(-logit)
        return 1.0 / (1.0 + z)

    else:
        z = math.exp(logit)
        return z / (1.0 + z)



def load_model(
    checkpoint_path="pcos_altrasound_model.pth",
    device=None
):

    if device is None:
        device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

    model = PCOSUltrasoundModel().to(device)

    state_dict = torch.load(
        checkpoint_path,
        map_location=device,
        weights_only=True
    )

    model.load_state_dict(state_dict)

    model.eval()

    return model, device




def predict_image(
    image_path,
    model,
    device=None,
    threshold=0.5
):

    if device is None:
        device = next(model.parameters()).device

    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    # Load image
    with Image.open(image_path) as img:
        img = img.convert("RGB")

        # Transform image
        x = image_transform(img).unsqueeze(0).to(device)

    # Prediction
    model.eval()

    with torch.inference_mode():

        raw_output = model(x)

        if raw_output.numel() != 1:
            raise ValueError(
                f"Expected single-logit output, "
                f"but received shape {tuple(raw_output.shape)}. "
                "Check your model architecture."
            )

        # Convert logit into probability
        visible_probability = logit_to_prob(raw_output)

    not_visible_probability = 1.0 - visible_probability

    # Category prediction
    if visible_probability > threshold:

        category = "Visible"
        probability = visible_probability

    else:

        category = "Not-visible"
        probability = not_visible_probability

    return {
        "category": category,
        "probability": probability,

        "probabilities": {
            "Visible": visible_probability,
            "Not-visible": not_visible_probability
        }
    }
