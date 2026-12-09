import base64
import io
import tempfile
import warnings
from pathlib import Path
from threading import Lock

import numpy as np
from PIL import Image

from services.pcosGradcam import explain_image


# Model path
BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = (
    BASE_DIR
    / "models"
    / "final_model_c"
    / "pcos_altrasound_model.pth"
)

MAX_IMAGE_SIZE = 10 * 1024 * 1024
MAX_PIXELS = 20_000_000

MODEL_LOCK = Lock()


# Convert image into frontend-compatible Base64
def encode_image(image):

    buffer = io.BytesIO()

    image.save(buffer, format="PNG")

    encoded = base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")

    return f"data:image/png;base64,{encoded}"


# Main prediction function
def predict_ultrasound(image_bytes: bytes):

    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            "Ultrasound model weights not found."
        )

    if not image_bytes:
        raise ValueError("Please upload an image.")

    if len(image_bytes) > MAX_IMAGE_SIZE:
        raise ValueError(
            "Image size must be below 10 MB."
        )

    # Validate uploaded image
    try:
        with warnings.catch_warnings():

            warnings.simplefilter(
                "error",
                Image.DecompressionBombWarning
            )

            with Image.open(
                io.BytesIO(image_bytes)
            ) as uploaded:

                if uploaded.format not in {
                    "JPEG", "PNG"
                }:
                    raise ValueError(
                        "Only JPG and PNG images are supported."
                    )

                if uploaded.width * uploaded.height > MAX_PIXELS:
                    raise ValueError(
                        "Image resolution is too large."
                    )

                image = uploaded.convert("RGB")

    except Exception as error:
        raise ValueError(
            "Invalid or unsupported image."
        ) from error

    original_size = list(image.size)

    # Temporary image for existing Grad-CAM module
    with tempfile.TemporaryDirectory() as temp_dir:

        image_path = Path(temp_dir) / "ultrasound.png"

        image.save(image_path, format="PNG")

        # Generate prediction and explanation
        with MODEL_LOCK:

            visualization, grayscale_cam, prediction = (
                explain_image(
                    image_path=image_path,
                    checkpoint_path=MODEL_PATH,
                    device="cpu",
                    image_weight=0.5
                )
            )

    # Prediction information
    category = prediction["category"]

    visible_score = float(
        prediction["probabilities"]["Visible"]
    )

    not_visible_score = float(
        prediction["probabilities"]["Not-visible"]
    )

    if not np.isfinite(
        [visible_score, not_visible_score]
    ).all():
        raise RuntimeError("Invalid model output.")

    predicted_class = int(category == "Visible")

    # Prepare images
    original_image = image.resize((224, 224))

    gradcam_image = Image.fromarray(
        visualization.astype(np.uint8)
    )

    grayscale_cam = np.asarray(grayscale_cam)

    cam_available = bool(
        np.isfinite(grayscale_cam).all()
        and grayscale_cam.max() > 1e-6
        and np.ptp(grayscale_cam) > 1e-6
    )

    # Prepare response
    return {

        "model": "c_custom_cnn",

        "model_name": "Ultrasound CNN",

        "prediction": predicted_class,

        "prediction_label": category,

        "model_score": visible_score,

        "model_score_percentage": round(
            visible_score * 100, 2
        ),

        "threshold": 0.5,

        "probabilities": {
            "Visible": visible_score,
            "Not-visible": not_visible_score
        },

        "image_size": original_size,

        "original_image": encode_image(
            original_image
        ),

        "gradcam_image": (
            encode_image(gradcam_image)
            if cam_available else None
        ),

        "gradcam_available": cam_available,

        "gradcam_target": category,

        "gradcam_explanation": (
            "Highlighted areas show regions that "
            "influenced the model's prediction. "
            "They do not identify confirmed cysts."
            if cam_available else
            "The model did not produce an informative "
            "heatmap for this image."
        ),

        "validation_status": "experimental",

        "disclaimer": (
            "This is an experimental AI screening "
            "result, not a medical diagnosis. "
            "Model accuracy has not been clinically "
            "validated."
        )
    }