import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

CITY_MAP = {
    "bogota": "Bogotá",
    "medellin": "Medellín",
    "sopo": "Sopó",
    "tenjo": "Tenjo",
}


def _strip_accents(value):
    return "".join(
        character
        for character in unicodedata.normalize("NFKD", value)
        if not unicodedata.combining(character)
    )


def _normalize_header(column):
    return column.strip().lstrip("\ufeff").lower().replace(" ", "_")


def _parse_date(value):
    value = str(value).strip()
    for date_format in ["%d/%m/%Y", "%Y/%m/%d", "%d-%m-%y", "%d.%m.%Y", "%Y-%m-%d", "%m/%d/%Y"]:
        parsed = pd.to_datetime(value, format=date_format, errors="coerce")
        if pd.notna(parsed):
            return parsed
    return pd.NaT


def _parse_discount(value):
    if pd.isna(value):
        return np.nan
    text = str(value).strip().lower()
    if text in {"", "n/a", "nan"}:
        return np.nan
    if text.endswith("%"):
        return float(text[:-1].strip().replace(",", ".")) / 100
    number = float(text.replace(",", "."))
    return number / 100 if number > 1 else number


def _parse_weight(value):
    if pd.isna(value):
        return np.nan
    text = str(value).strip().lower()
    if text in {"", "n/a", "nan"}:
        return np.nan
    text = text.replace("ton", "").replace("kg", "").replace("g", "")
    text = text.replace(",", ".").strip()
    return float(text)


def _parse_price(value):
    if pd.isna(value):
        return np.nan
    text = str(value).strip().replace("$", "").replace("COP", "").replace(" ", "")
    if text in {"", "n/a", "nan"}:
        return np.nan
    text = text.replace(",", "")
    if text.count(".") > 1:
        parts = text.split(".")
        text = "".join(parts[:-1]) + "." + parts[-1]
    return float(text)


def main():
    df = pd.read_csv("data/ventas.csv")
    df.columns = [_normalize_header(column) for column in df.columns]

    df["supplier"] = df["supplier"].astype(str).str.strip().str.replace(
        r"\s+", " ", regex=True
    )
    df["country"] = "COL"

    cities = (
        df["city"].astype(str).str.strip().map(_strip_accents).str.lower()
    )
    df["city"] = cities.map(CITY_MAP).fillna("Bogotá")

    df["purchase_date"] = df["purchase_date"].map(_parse_date).dt.strftime(
        "%Y-%m-%d"
    )
    df["discount"] = df["discount"].map(_parse_discount)
    df["weight"] = df["weight"].map(_parse_weight)
    df["units"] = pd.to_numeric(df["units"], errors="coerce")
    df["unit_price"] = df["unit_price"].map(_parse_price)

    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(submission_dir / "ventas.csv", index=False)


if __name__ == "__main__":
    main()
