from services.model_a_service import explain_prediction
import json

sample_input = {
    "Age (yrs)": 25,
    "BMI": 27.5,
    "Cycle(R/I)": 4,
    "Cycle length(days)": 5,
    "Weight gain(Y/N)": 1,
    "hair growth(Y/N)": 1,
    "Skin darkening (Y/N)": 1,
    "Hair loss(Y/N)": 1,
    "Pimples(Y/N)": 1,
    "Fast food (Y/N)": 1,
    "Reg.Exercise(Y/N)": 0
}

result = explain_prediction(sample_input)

print(json.dumps(result, indent=4))