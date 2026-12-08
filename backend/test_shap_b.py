from services.model_b_service import explain_prediction
import json

sample_input = {
    "FSH(mIU/mL)": 6.5,
    "LH(mIU/mL)": 12.8,
    "AMH(ng/mL)": 7.2,
    "TSH (mIU/L)": 2.5,
    "PRL(ng/mL)": 18.0,
    "Vit D3 (ng/mL)": 22.0,
    "PRG(ng/mL)": 0.8,
    "Follicle No. (L)": 15,
    "Follicle No. (R)": 18,
    "Avg. F size (L) (mm)": 5.2,
    "Avg. F size (R) (mm)": 5.8,
    "Endometrium (mm)": 7.5
}

result = explain_prediction(sample_input)

print(json.dumps(result, indent=4))