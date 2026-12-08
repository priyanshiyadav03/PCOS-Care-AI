from pathlib import Path
import json
import math
import joblib
import pandas as pd


# 1. Model folder location
MODEL_DIR = (
    Path(__file__).resolve().parents[1]
    / "models"
    / "final_model_a"
)


# 2. Load trained models
MODELS = {
    "a_svm": joblib.load(
        MODEL_DIR / "a_svm.pkl"
    ),

    "a_logistic_high_recall": joblib.load(
        MODEL_DIR / "a_logistic_high_recall.pkl"
    )
}


# 3. Load metadata
with open(
    MODEL_DIR / "metadata.json",
    "r",
    encoding="utf-8"
) as file:
    METADATA = json.load(file)


# 4. Model A input features
FEATURES = [
    "Age (yrs)",
    "BMI",
    "Cycle(R/I)",
    "Cycle length(days)",
    "Weight gain(Y/N)",
    "hair growth(Y/N)",
    "Skin darkening (Y/N)",
    "Hair loss(Y/N)",
    "Pimples(Y/N)",
    "Fast food (Y/N)",
    "Reg.Exercise(Y/N)"
]


# 5. Validate user input
def validate_input(input_data):

    validated = {}

    for feature in FEATURES:

        if feature not in input_data:
            raise ValueError(
                f"Missing feature: {feature}"
            )

        try:
            value = float(input_data[feature])
        except (ValueError, TypeError):
            raise ValueError(
                f"Invalid value for {feature}"
            )

        if not math.isfinite(value):
            raise ValueError(
                f"{feature} must be finite"
            )

        if feature == "Age (yrs)":
            if not value.is_integer() or not 20 <= value <= 48:
                raise ValueError(
                    "Age must be an integer between 20 and 48"
                )

        elif feature == "BMI":
            if not 12.4 <= value <= 38.9:
                raise ValueError(
                    "BMI must be between 12.4 and 38.9"
                )

        elif feature == "Cycle(R/I)":
            if value not in [2, 4]:
                raise ValueError(
                    "Cycle code must be 2 or 4"
                )

        elif feature == "Cycle length(days)":
            if not value.is_integer() or not 0 <= value <= 12:
                raise ValueError(
                    "Cycle length field must be an integer between 0 and 12"
                )

        else:
            if value not in [0, 1]:
                raise ValueError(
                    f"{feature} must be 0 or 1"
                )

        validated[feature] = value

    return validated


# 6. Prediction function
def predict_pcos(input_data, model_key="a_svm"):

    if model_key not in MODELS:
        raise ValueError("Invalid model selected")

    validated = validate_input(input_data)

    bundle = MODELS[model_key]

    model = bundle["model"]
    threshold = float(bundle["threshold"])
    features = bundle["features"]

    # Convert user input into DataFrame
    input_df = pd.DataFrame(
        [validated],
        columns=features
    )

    # Calculate positive class score
    positive_index = list(model.classes_).index(
        bundle["positive_class"]
    )

    probability = float(
        model.predict_proba(input_df)[0][positive_index]
    )

    # Apply saved decision threshold
    prediction = int(probability >= threshold)

    # Return prediction result
    return {
        "model": model_key,

        "model_name": bundle["model_name"],

        "prediction": prediction,

        "prediction_label": (
            "PCOS Positive Pattern"
            if prediction == 1
            else "PCOS Negative Pattern"
        ),

        "model_score": probability,

        "model_score_percentage": round(
            probability * 100, 2
        ),

        "threshold": threshold,

        "features_used": features,

        "disclaimer": (
            "Experimental screening result. "
            "Not a medical diagnosis."
        )
    }


# 7. Return model metadata
def get_metadata():
    return METADATA

# 8. SHAP Explainability

import shap
import numpy as np
from functools import lru_cache


# Load SHAP background data
SHAP_BACKGROUND = joblib.load(
    MODEL_DIR / "shap_background.pkl"
)


# Prediction wrapper for SHAP
def shap_predict(data):

    bundle = MODELS["a_svm"]
    model = bundle["model"]

    input_df = pd.DataFrame(
        data,
        columns=bundle["features"]
    )

    positive_index = list(model.classes_).index(
        bundle["positive_class"]
    )

    return model.predict_proba(
        input_df
    )[:, positive_index]


# Create and cache SHAP explainer
@lru_cache(maxsize=1)
def get_shap_explainer():

    background = pd.DataFrame(
        SHAP_BACKGROUND,
        columns=FEATURES
    )

    return shap.KernelExplainer(
        shap_predict,
        background
    )


# Generate individual prediction explanation
def explain_prediction(input_data):

    validated = validate_input(input_data)

    input_df = pd.DataFrame(
        [validated],
        columns=FEATURES
    )

    result = predict_pcos(
        input_data,
        model_key="a_svm"
    )

    explainer = get_shap_explainer()

    shap_values = explainer.shap_values(
        input_df,
        nsamples=200,
        silent=True
    )

    values = np.asarray(
        shap_values
    ).reshape(-1)

    base_value = float(
        np.asarray(
            explainer.expected_value
        ).reshape(-1)[0]
    )

    explanations = []

    for feature, value in zip(FEATURES, values):

        feature_info = METADATA.get(
            "features", {}
        ).get(feature, {})

        explanations.append({
            "feature": feature,

            "display_name": feature_info.get(
                "display_name", feature
            ),

            "value": validated[feature],

            "shap_value": float(value),

            "impact": (
                "Increases model score"
                if value > 0
                else "Decreases model score"
                if value < 0
                else "Neutral"
            )
        })

    # Sort by absolute SHAP contribution
    explanations.sort(
        key=lambda x: abs(x["shap_value"]),
        reverse=True
    )

    reconstructed_score = (
        base_value + float(np.sum(values))
    )

    result["base_value"] = base_value

    result["feature_explanations"] = explanations

    result["shap_consistency"] = {
        "reconstructed_score": reconstructed_score,

        "actual_score": result["model_score"],

        "is_consistent": bool(
            np.isclose(
                reconstructed_score,
                result["model_score"],
                atol=1e-5,
                rtol=0
            )
        )
    }

    return result