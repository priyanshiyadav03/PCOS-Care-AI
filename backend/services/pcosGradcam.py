from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn as nn
import matplotlib.pyplot as plt
from PIL import Image

from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.image import show_cam_on_image

from services.predictor import load_model, image_transform, predict_image


class BinaryLogitTarget:
    def __init__(self, explain_visible=True):
        self.explain_visible = explain_visible

    def __call__(self, model_output):
        score = model_output.reshape(-1)[0]

        return score if self.explain_visible else -score


def find_last_conv_layer(model):
    """Return the last Conv2d layer in the model."""
    conv_layers = [
        (name, layer)
        for name, layer in model.named_modules()
        if isinstance(layer, nn.Conv2d)
    ]

    if not conv_layers:
        raise ValueError(
            "No nn.Conv2d layer was found in the model. "
            "Grad-CAM needs a spatial feature layer; inspect your architecture."
        )

    layer_name, layer = conv_layers[-1]
    return layer_name, layer


def explain_image(
    image_path,
    checkpoint_path="pcos_altrasound_model.pth",
    device=None,
    explain_class="Visible",
    colormap=cv2.COLORMAP_INFERNO,
    image_weight=0.5,
    target_layer=None,
):
    if explain_class not in {"Visible", "Not-visible"}:
        raise ValueError(
            "explain_class must be either 'Visible' or 'Not-visible'."
        )

    if not 0.0 <= image_weight <= 1.0:
        raise ValueError("image_weight must be between 0 and 1.")

    image_path = Path(image_path)
    if not image_path.is_file():
        raise FileNotFoundError(f"Image not found: {image_path}")

    model, device = load_model(
        checkpoint_path=checkpoint_path,
        device=device,
    )
    model.eval()

    prediction = predict_image(
        image_path=image_path,
        model=model,
        device=device,
    )
    explain_class = prediction['category']
    
    with Image.open(image_path) as pil_image:
        pil_image = pil_image.convert("RGB").resize((224, 224))
        rgb_img = np.asarray(pil_image, dtype=np.float32) / 255.0

    # Use exactly the same transform as predictor.py for model input.
    with Image.open(image_path) as pil_image:
        pil_image = pil_image.convert("RGB")
        input_tensor = image_transform(pil_image).unsqueeze(0).to(device)

    # Select the last convolutional layer unless the caller supplies one.
    if target_layer is None:
        target_layer_name, target_layer = find_last_conv_layer(model)
        print(f"Grad-CAM target layer: {target_layer_name}")
    else:
        print(f"Grad-CAM target layer: {target_layer}")

    targets = [
        BinaryLogitTarget(explain_visible=(explain_class == "Visible"))
    ]

    # Do NOT wrap this call in torch.no_grad() or torch.inference_mode().
    # Grad-CAM needs gradients to calculate the explanation.
    with GradCAM(model=model, target_layers=[target_layer]) as cam:
        grayscale_cam_batch = cam(
            input_tensor=input_tensor,
            targets=targets,
        )

    grayscale_cam = grayscale_cam_batch[0]

    visualization = show_cam_on_image(
        rgb_img,
        grayscale_cam,
        use_rgb=True,
        image_weight=image_weight,
        colormap=colormap,
    )

    return visualization, grayscale_cam, prediction


def plot_explanation(
    image_path,
    visualization,
    grayscale_cam,
    cmap_name="inferno",
):
    """Display original image, grayscale CAM, and overlay with a colorbar."""
    with Image.open(image_path) as pil_image:
        original = pil_image.convert("RGB").resize((224, 224))

    original = np.asarray(original)

    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    axes[0].imshow(original)
    axes[0].set_title("Original Image")
    axes[0].axis("off")

    heatmap_plot = axes[1].imshow(grayscale_cam, cmap=cmap_name, vmin=0, vmax=1)
    axes[1].set_title("Grayscale Grad-CAM")
    axes[1].axis("off")
    fig.colorbar(heatmap_plot, ax=axes[1], fraction=0.046, pad=0.04,
                 label="Relative importance")

    axes[2].imshow(visualization)
    axes[2].set_title("Grad-CAM Overlay")
    axes[2].axis("off")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":

    IMAGE_PATH = input(
        "Enter ultrasound image path: "
    ).strip().strip('"')

    CHECKPOINT_PATH = (
        Path(__file__).resolve().parents[1]
        / "models"
        / "final_model_c"
        / "pcos_altrasound_model.pth"
    )

    visualization, grayscale_cam, prediction = explain_image(
        image_path=IMAGE_PATH,
        checkpoint_path=CHECKPOINT_PATH,
        explain_class="Visible",
        colormap=cv2.COLORMAP_INFERNO,
        image_weight=0.5,
    )

    print("Prediction:", prediction)
    print("Visualization shape:", visualization.shape)
    print("Grayscale CAM shape:", grayscale_cam.shape)

    print("Grad-CAM Min:", grayscale_cam.min())
    print("Grad-CAM Max:", grayscale_cam.max())
    print("Grad-CAM Mean:", grayscale_cam.mean())
    print("Grad-CAM Std:", grayscale_cam.std())
    print("Grad-CAM Range:", np.ptp(grayscale_cam))

    plot_explanation(
        IMAGE_PATH,
        visualization,
        grayscale_cam,
        cmap_name="inferno",
    )
