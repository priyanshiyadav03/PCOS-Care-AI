from pathlib import Path
from functools import lru_cache
from io import BytesIO

import torch
import torch.nn as nn
from torchvision import transforms
from PIL import Image, UnidentifiedImageError


# 1. Model configuration

MODEL_DIR = (
    Path(__file__).resolve().parents[1]
    / "models"
    / "final_model_c"
)

MODEL_PATH = MODEL_DIR / "pcos_altrasound_model.pth"

DEVICE = torch.device("cpu")

THRESHOLD = 0.5

CLASS_LABELS = {
    0: "Not-visible",
    1: "Visible"
}


# 2. CNN Architecture

class PCOSUltrasoundModel(nn.Module):

    def __init__(self):

        super().__init__()

        self.features = nn.Sequential(

            nn.Conv2d(
                3, 32,
                kernel_size=3,
                padding="same"
            ),

            nn.ReLU(),

            nn.BatchNorm2d(32),

            nn.MaxPool2d(
                kernel_size=2,
                stride=2
            ),

            nn.Conv2d(
                32, 64,
                kernel_size=3,
                padding="same"
            ),

            nn.ReLU(),

            nn.BatchNorm2d(64),

            nn.MaxPool2d(
                kernel_size=2,
                stride=2
            )
        )

        self.classifier = nn.Sequential(

            nn.Flatten(),

            nn.Linear(64 * 56 * 56, 128),

            nn.ReLU(),

            nn.Dropout(p=0.4),

            nn.Linear(128, 64),

            nn.ReLU(),

            nn.Dropout(p=0.4),

            nn.Linear(64, 1)
        )

    def forward(self, x):

        x = self.features(x)

        x = self.classifier(x)

        return x


# 3. Load trained model

@lru_cache(maxsize=1)
def load_model():

    if not MODEL_PATH.is_file():

        raise FileNotFoundError(
            f"Model weights not found: {MODEL_PATH}"
        )

    model = PCOSUltrasoundModel()

    state_dict = torch.load(
        MODEL_PATH,
        map_location=DEVICE,
        weights_only=True
    )

    model.load_state_dict(
        state_dict,
        strict=True
    )

    model.to(DEVICE)

    model.eval()

    return model


# 4. Image preprocessing

TRANSFORM = transforms.Compose([

    transforms.Resize((224, 224)),

    transforms.ToTensor()
])


def preprocess_image(image_bytes):

    try:

        image = Image.open(
            BytesIO(image_bytes)
        ).convert("RGB")

    except (UnidentifiedImageError, OSError):

        raise ValueError(
            "Invalid or corrupted image file."
        )

    image_tensor = TRANSFORM(
        image
    ).unsqueeze(0).to(DEVICE)

    return image, image_tensor


# 5. Prediction service

def predict_ultrasound(image_bytes):

    model = load_model()

    image, image_tensor = preprocess_image(
        image_bytes
    )

    with torch.no_grad():

        logits = model(image_tensor)

        probability = torch.sigmoid(
            logits
        ).item()

    prediction = int(
        probability > THRESHOLD
    )

    return {

        "model": "c_custom_cnn",

        "model_name": "Model C - Ultrasound CNN",

        "prediction": prediction,

        "prediction_label": (
            "Polycystic Ovary Visible Pattern"
            if prediction == 1
            else "Polycystic Ovary Not-visible Pattern"
        ),

        "class_label": CLASS_LABELS[prediction],

        "model_score": probability,

        "model_score_percentage": round(
            probability * 100, 2
        ),

        "threshold": THRESHOLD,

        "image_size": [224, 224],

        "disclaimer": (
            "Experimental ultrasound classification. "
            "Not a medical diagnosis."
        )
    }