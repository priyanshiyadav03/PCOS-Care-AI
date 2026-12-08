from services.model_a_service import (
    explain_prediction as explain_a
)

from services.model_b_service import (
    explain_prediction as explain_b
)

from services.summary_service import generate_summary


sample_a = {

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


sample_b = {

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


print("\nGenerating symptom assessment...")

result_a = explain_a(sample_a)

result_a["input_data"] = sample_a


print("\nGenerating medical report assessment...")

result_b = explain_b(sample_b)

result_b["input_data"] = sample_b


results = {

    "a": result_a,

    "b": result_b,

    "c": None

}


print("\nGenerating patient health summary...")

response = generate_summary(results)


print("\n===== HEALTH ASSESSMENT SUMMARY =====\n")

print(response["summary"])


print("\n===== OVERALL FINDINGS =====\n")

print(response["overall_pattern"])


print("\n===== MEDICAL REFERENCES =====\n")

for source in response["sources"]:

    print(source["title"])

    print(source["url"])

    print()


print(response["disclaimer"])