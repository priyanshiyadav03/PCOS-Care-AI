DISCLAIMER = (
    "This assessment is for health awareness only "
    "and does not confirm or rule out PCOS."
)


SYMPTOMS = {
    "Weight gain(Y/N)": "weight gain",
    "hair growth(Y/N)": "excessive hair growth",
    "Skin darkening (Y/N)": "skin darkening",
    "Hair loss(Y/N)": "hair loss",
    "Pimples(Y/N)": "acne"
}


CLINICAL_FEATURES = {
    "FSH(mIU/mL)": ("FSH", "mIU/mL"),
    "LH(mIU/mL)": ("LH", "mIU/mL"),
    "AMH(ng/mL)": ("AMH", "ng/mL"),
    "TSH (mIU/L)": ("TSH", "mIU/L"),
    "PRL(ng/mL)": ("Prolactin", "ng/mL"),
    "Vit D3 (ng/mL)": ("Vitamin D3", "ng/mL"),
    "PRG(ng/mL)": ("Progesterone", "ng/mL"),
    "Follicle No. (L)": ("Left ovary follicle count", ""),
    "Follicle No. (R)": ("Right ovary follicle count", ""),
    "Avg. F size (L) (mm)": ("Left average follicle size", "mm"),
    "Avg. F size (R) (mm)": ("Right average follicle size", "mm"),
    "Endometrium (mm)": ("Endometrium thickness", "mm")
}


def extract_values(result):

    if not result:
        return {}

    values = dict(result.get("input_data") or {})

    for item in result.get("feature_explanations", []):

        feature = item.get("feature")

        if feature and feature not in values:

            values[feature] = item.get("value")

    return values


def get_overall_pattern(results):

    a = results.get("a")
    b = results.get("b")

    if a and b:

        if a["prediction"] == 1 and b["prediction"] == 1:

            return (
                "Both symptom and medical report screenings "
                "identified patterns associated with PCOS."
            )

        if a["prediction"] == 0 and b["prediction"] == 0:

            return (
                "Neither symptom nor medical report screening "
                "identified a positive PCOS-associated pattern. "
                "However, PCOS cannot be ruled out."
            )

        return (
            "Your symptom and medical report screening "
            "findings differ. The results are inconclusive."
        )

    return (
        "Only a partial screening assessment is available."
    )


def prepare_assessments(results):

    assessments = []

    names = {
        "a": "Symptom Assessment",
        "b": "Medical Report Assessment",
        "c": "Ultrasound Image Assessment"
    }

    for key, name in names.items():

        result = results.get(key)

        if not result:

            assessments.append({
                "assessment": name,
                "status": "Not completed"
            })

            continue

        prediction = result.get("prediction")

        if prediction not in (0, 1):

            raise ValueError(
                f"Invalid prediction for {name}."
            )

        if key == "c":

            finding = (
                "Polycystic ovarian image pattern detected."
                if prediction == 1
                else
                "Polycystic ovarian image pattern not detected."
            )

        else:

            finding = (
                "PCOS-associated screening pattern identified."
                if prediction == 1
                else
                "Positive PCOS-associated pattern not identified."
            )

        assessments.append({
            "assessment": name,
            "status": "Completed",
            "finding": finding
        })

    return assessments


def symptom_summary(values):

    reported = [

        name

        for feature, name in SYMPTOMS.items()

        if values.get(feature) == 1

    ]

    if reported:

        return (
            "You reported " + ", ".join(reported) + ". "
            "These symptoms can occur in PCOS, but may "
            "also have other explanations."
        )

    if all(
        values.get(feature) == 0
        for feature in SYMPTOMS
    ):

        return (
            "None of the listed symptoms were reported. "
            "This alone does not exclude PCOS."
        )

    return (
        "Detailed symptom information is incomplete "
        "or unavailable."
    )


def clinical_summary(values):

    findings = []

    for feature, (name, unit) in CLINICAL_FEATURES.items():

        value = values.get(feature)

        if value is not None:

            findings.append(
                f"- {name}: {value:g} {unit}".strip()
            )

    if not findings:

        return (
            "Detailed medical report values are unavailable."
        )

    return (
        "Your submitted medical report includes:\n\n"
        + "\n".join(findings)
        + "\n\nThese measurements require interpretation "
          "using appropriate laboratory reference ranges, "
          "medical history and clinical context. "
          "This screening cannot establish whether "
          "individual values are abnormal."
    )


def screening_influences(result, allowed):

    if not result:
        return []

    explanations = result.get(
        "feature_explanations", []
    )

    selected = [

        item

        for item in explanations

        if item.get("feature") in allowed
        and item.get("shap_value", 0) > 0

    ]

    selected.sort(
        key=lambda item: item["shap_value"],
        reverse=True
    )

    names = []

    for item in selected[:3]:

        feature = item["feature"]

        if feature in SYMPTOMS:

            name = SYMPTOMS[feature]

        else:

            name = CLINICAL_FEATURES[feature][0]

        names.append(name)

    return names


def health_guidance(values):

    guidance = []

    if values.get("Fast food (Y/N)") == 1:

        guidance.append(
            "- **Balanced nutrition:** Consider choosing "
            "more vegetables, fruits, whole grains and "
            "protein-rich foods, while limiting frequent "
            "fast food consumption."
        )

    if values.get("Reg.Exercise(Y/N)") == 0:

        guidance.append(
            "- **Physical activity:** Consider gradually "
            "including enjoyable physical activity, "
            "such as walking, according to your ability."
        )

    if values.get("Weight gain(Y/N)") == 1:

        guidance.append(
            "- **Weight changes:** Discuss persistent or "
            "unexplained weight changes with a healthcare "
            "professional. Focus on sustainable health "
            "habits rather than restrictive diets."
        )

    if (
        values.get("hair growth(Y/N)") == 1
        or values.get("Hair loss(Y/N)") == 1
        or values.get("Pimples(Y/N)") == 1
        or values.get("Skin darkening (Y/N)") == 1
    ):

        guidance.append(
            "- **Skin and hair concerns:** Discuss persistent "
            "skin or hair symptoms with a healthcare "
            "professional to understand possible causes "
            "and appropriate management."
        )

    guidance.append(
        "- **Menstrual health:** Keeping a record of period "
        "dates and symptoms may help during a medical "
        "consultation."
    )

    return "\n\n".join(guidance)


def generate_summary(results):

    if not any(
        results.get(key)
        for key in ("a", "b", "c")
    ):

        raise ValueError(
            "Please complete at least one assessment."
        )

    assessments = prepare_assessments(results)

    overall = get_overall_pattern(results)

    a = results.get("a")
    b = results.get("b")
    c = results.get("c")

    a_values = extract_values(a)
    b_values = extract_values(b)

    sections = [
        "## Understanding Your Health",
        overall
    ]

    sections.append(
        "## What Your Findings Mean"
    )

    if a:

        sections.append(
            "**Symptom Assessment**\n\n"
            + symptom_summary(a_values)
        )

    else:

        sections.append(
            "The symptom assessment has not been completed."
        )

    if b:

        sections.append(
            "**Medical Report Assessment**\n\n"
            + clinical_summary(b_values)
        )

    else:

        sections.append(
            "The medical report assessment has not "
            "been completed."
        )

    if c:

        image_finding = (
            "The experimental image screening detected "
            "a polycystic ovarian pattern."
            if c["prediction"] == 1
            else
            "The experimental image screening did not "
            "detect a polycystic ovarian pattern."
        )

        sections.append(
            "**Ultrasound Image Assessment**\n\n"
            + image_finding
            + " This is not a clinical ultrasound diagnosis."
        )

    else:

        sections.append(
            "The automated ultrasound image assessment "
            "has not been completed. A healthcare "
            "professional can determine whether further "
            "imaging is necessary."
        )

    sections.append(
        "## Areas That Need Attention"
    )

    a_factors = screening_influences(a, SYMPTOMS)

    b_factors = screening_influences(
        b, CLINICAL_FEATURES
    )

    if a_factors:

        sections.append(
            "The symptom findings that contributed most "
            "towards a positive screening pattern include "
            + ", ".join(a_factors) + "."
        )

    if b_factors:

        sections.append(
            "The medical report measurements that "
            "contributed most towards a positive "
            "screening pattern include "
            + ", ".join(b_factors) + "."
        )

    sections.append(
        "Screening influences do not establish the cause "
        "of a condition or confirm a medical abnormality."
    )

    sections.append(
        "## How You Can Support Your Health"
    )

    sections.append(
        health_guidance(a_values)
    )

    sections.append(
        "## Next Steps"
    )

    sections.append(
        "Consider discussing your reported symptoms and "
        "available medical reports with a qualified "
        "healthcare professional. They can determine "
        "whether additional evaluation is appropriate."
    )

    sources = [

        {
            "title": "Polycystic ovary syndrome",
            "organization": "World Health Organization",
            "url": (
                "https://www.who.int/news-room/"
                "fact-sheets/detail/polycystic-ovary-syndrome"
            )
        },

        {
            "title": "International Evidence-Based PCOS Guidelines 2023",
            "organization": "International PCOS Guideline",
            "url": (
                "https://pmc.ncbi.nlm.nih.gov/"
                "articles/PMC10477934/"
            )
        }

    ]

    return {
        "summary": "\n\n".join(sections),
        "overall_pattern": overall,
        "assessments": assessments,
        "sources": sources,
        "disclaimer": DISCLAIMER
    }