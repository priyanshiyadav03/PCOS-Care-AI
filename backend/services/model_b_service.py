from pathlib import Path
import json
import math
import joblib
import pandas as pd


# 1. Model folder location
MODEL_DIR = (
    Path(__file__).resolve().parents[1]
    / "models"
    / "final_model_b"
)


# 2. Load trained models
MODELS = {
    "b1_logistic_regression": joblib.load(
        MODEL_DIR / "b1_logistic_regression.pkl"
    ),

    "b2_random_forest": joblib.load(
        MODEL_DIR / "b2_random_forest.pkl"
    ),

    "b2_logistic_high_recall": joblib.load(
        MODEL_DIR / "b2_logistic_high_recall.pkl"
    )
}


# 3. Load metadata
with open(
    MODEL_DIR / "metadata.json",
    "r",
    encoding="utf-8"
) as file:
    METADATA = json.load(file)


# 4. Validate clinical inputs
def validate_input(input_data, model_key):

    features = MODELS[model_key]["features"]

    validated = {}

    for feature in features:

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

        if value < 0:
            raise ValueError(
                f"{feature} cannot be negative"
            )

        if feature in [
            "Follicle No. (L)",
            "Follicle No. (R)"
        ]:
            if not value.is_integer():
                raise ValueError(
                    f"{feature} must be an integer"
                )

        validated[feature] = value

    return validated


# 5. Prediction function
def predict_pcos(
    input_data,
    model_key="b2_random_forest"
):

    if model_key not in MODELS:
        raise ValueError("Invalid model selected")

    validated = validate_input(
        input_data,
        model_key
    )

    bundle = MODELS[model_key]

    model = bundle["model"]
    threshold = float(bundle["threshold"])
    features = bundle["features"]

    input_df = pd.DataFrame(
        [validated],
        columns=features
    )

    positive_index = list(model.classes_).index(
        bundle["positive_class"]
    )

    probability = float(
        model.predict_proba(input_df)[0][positive_index]
    )

    prediction = int(probability >= threshold)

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


# 6. Return metadata
def get_metadata():
    return METADATA

# 7. SHAP Explainability

import shap
import numpy as np
from functools import lru_cache


# Load background data
SHAP_BACKGROUND = joblib.load(
    MODEL_DIR / "shap_background.pkl"
)


# Create and cache SHAP explainer
@lru_cache(maxsize=1)
def get_shap_explainer():

    bundle = MODELS["b2_random_forest"]

    pipeline = bundle["model"]

    features = bundle["features"]

    background_df = pd.DataFrame(
        SHAP_BACKGROUND,
        columns=features
    )

    # Extract preprocessing pipeline
    preprocessor = pipeline[:-1]

    # Extract trained Random Forest
    classifier = pipeline.steps[-1][1]

    # Transform background data
    background_transformed = (
        preprocessor.transform(background_df)
    )

    # Create TreeExplainer
    explainer = shap.TreeExplainer(
        classifier,
        data=background_transformed,
        feature_perturbation="interventional",
        model_output="probability"
    )

    return explainer, preprocessor


# Generate SHAP explanation
def explain_prediction(input_data):

    model_key = "b2_random_forest"

    validated = validate_input(
        input_data,
        model_key
    )

    bundle = MODELS[model_key]

    features = bundle["features"]

    input_df = pd.DataFrame(
        [validated],
        columns=features
    )

    # Get normal prediction
    result = predict_pcos(
        input_data,
        model_key=model_key
    )

    # Get SHAP explainer
    explainer, preprocessor = (
        get_shap_explainer()
    )

    # Transform input
    transformed_input = (
        preprocessor.transform(input_df)
    )

    # Calculate SHAP values
    shap_values = explainer.shap_values(
        transformed_input
    )

    classifier = bundle["model"].steps[-1][1]

    positive_index = list(
        classifier.classes_
    ).index(bundle["positive_class"])

    # Handle SHAP output format
    if isinstance(shap_values, list):

        values = np.asarray(
            shap_values[positive_index]
        )[0]

    else:

        shap_array = np.asarray(shap_values)

        if shap_array.ndim == 3:

            values = shap_array[
                0, :, positive_index
            ]

        else:

            values = shap_array[0]

    # Get base value
    expected = np.asarray(
        explainer.expected_value
    ).reshape(-1)

    base_value = float(
        expected[positive_index]
        if len(expected) > 1
        else expected[0]
    )

    # Map transformed features to original features
    transformed_names = (
        preprocessor.get_feature_names_out()
    )

    contributions = {
        feature: 0.0 for feature in features
    }

    for name, value in zip(
        transformed_names, values
    ):

        original_name = name.split("__", 1)[-1]

        if original_name not in contributions:
            raise ValueError(
                f"Unknown transformed feature: {name}"
            )

        contributions[original_name] += float(value)

    # Prepare feature explanations
    explanations = []

    for feature in features:

        value = contributions[feature]

        feature_info = METADATA.get(
            "features", {}
        ).get(feature, {})

        explanations.append({

            "feature": feature,

            "display_name": feature_info.get(
                "display_name", feature
            ),

            "value": validated[feature],

            "unit": feature_info.get(
                "unit", ""
            ),

            "shap_value": float(value),

            "impact": (
                "Increases model score"
                if value > 0
                else "Decreases model score"
                if value < 0
                else "Neutral"
            )
        })

    # Sort by importance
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

        "absolute_error": abs(
            reconstructed_score -
            result["model_score"]
        ),

        "is_consistent": bool(
            np.isclose(
                reconstructed_score,
                result["model_score"],
                atol=1e-4,
                rtol=0
            )
        )
    }

    return result