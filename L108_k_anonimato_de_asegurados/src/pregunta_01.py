import json
from pathlib import Path

import pandas as pd

K = 5

SCHEMES = {
    "with_children": ["age_group", "sex", "bmi_group", "children_group", "region"],
    "without_children": ["age_group", "sex", "bmi_group", "region"],
}


def _age_group(age):
    if age < 30:
        return "18-29"
    if age < 40:
        return "30-39"
    if age < 50:
        return "40-49"
    return "50-64"


def _bmi_group(bmi):
    if bmi < 18.5:
        return "bajo peso"
    if bmi < 25:
        return "normal"
    if bmi < 30:
        return "sobrepeso"
    return "obesidad"


def _children_group(children):
    if children == 0:
        return "0"
    if children <= 2:
        return "1-2"
    return "3+"


def _evaluate(df, quasi_identifiers):
    sizes = df.groupby(quasi_identifiers, dropna=False)["smoker"].transform("size")
    published = df[sizes >= K].copy()

    published_classes = published.groupby(quasi_identifiers, dropna=False)[
        "smoker"
    ].nunique()
    diversity = published.groupby(quasi_identifiers, dropna=False)[
        "smoker"
    ].transform("nunique")

    summary = {
        "quasi_identifiers": list(quasi_identifiers),
        "equivalence_classes": int(df.groupby(quasi_identifiers, dropna=False).ngroups),
        "k_before_suppression": int(sizes.min()),
        "suppressed_records": int((sizes < K).sum()),
        "published_records": int(len(published)),
        "published_classes": int(published_classes.size),
        "classes_without_smoker_diversity": int((published_classes == 1).sum()),
        "records_without_smoker_diversity": int((diversity == 1).sum()),
    }
    return summary, published


def pregunta_01():
    df = pd.read_csv("data/insurance.csv.gz")

    original_quasi = ["age", "sex", "bmi", "children", "region"]
    original_sizes = df.groupby(original_quasi)["smoker"].transform("size")

    df["age_group"] = df["age"].map(_age_group)
    df["bmi_group"] = df["bmi"].map(_bmi_group)
    df["children_group"] = df["children"].map(_children_group)

    report = {
        "original_k": int(original_sizes.min()),
        "original_unique_records": int((original_sizes == 1).sum()),
        "schemes": {},
    }

    publications = {}
    for name, quasi in SCHEMES.items():
        report["schemes"][name], publications[name] = _evaluate(df, quasi)

    selected = min(
        report["schemes"],
        key=lambda name: report["schemes"][name]["suppressed_records"],
    )
    published = publications[selected]

    report["selected_scheme"] = selected
    report["mean_charges_original"] = float(df["charges"].mean())
    report["mean_charges_published"] = float(published["charges"].mean())
    report["smoker_rate_original"] = float((df["smoker"] == "yes").mean())
    report["smoker_rate_published"] = float((published["smoker"] == "yes").mean())

    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)

    (submission_dir / "privacy_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    columns = list(SCHEMES[selected]) + ["smoker", "charges"]
    published[columns].to_csv(
        submission_dir / "insurance_published.csv", index=False
    )

    return report
