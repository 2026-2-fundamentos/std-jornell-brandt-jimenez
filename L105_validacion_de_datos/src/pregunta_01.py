import json
import re
from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = [
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
]

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def main():
    df = pd.read_csv("data/ventas.csv.gz", dtype=str, keep_default_na=False)
    df.columns = [
        column.strip().lstrip("\ufeff").lower().replace(" ", "_")
        for column in df.columns
    ]

    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    unexpected = sorted(column for column in df.columns if column not in REQUIRED_COLUMNS)

    def is_missing(series):
        return series.str.strip().isin(["", "N/A"])

    missing_counts = {
        column: int(is_missing(df[column]).sum())
        for column in REQUIRED_COLUMNS
        if column in df.columns
    }

    invalid_email_count = int(
        (~df["contact_email"].str.strip().str.match(EMAIL_PATTERN)).sum()
    )

    invalid_unit_count = 0
    for value in df["units"]:
        value = value.strip()
        if value == "" or value == "N/A":
            continue
        try:
            number = float(value)
        except ValueError:
            invalid_unit_count += 1
            continue
        if number <= 0 or number != int(number):
            invalid_unit_count += 1

    report = {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_required_columns": sorted(missing),
        "unexpected_columns": unexpected,
        "duplicate_row_count": int(df.duplicated().sum()),
        "duplicate_supplier_id_row_count": int(
            df["supplier_id"].duplicated(keep=False).sum()
        ),
        "missing_value_count_by_column": missing_counts,
        "invalid_email_count": invalid_email_count,
        "invalid_unit_count": invalid_unit_count,
        "country_values": sorted(df["country"].unique().tolist()),
    }

    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)
    (submission_dir / "data_quality_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report
