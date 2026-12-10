from pathlib import Path

import pandas as pd

TEXT_COLUMNS = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "línea_credito",
]


def _parse_dates(values):
    dates = pd.to_datetime(values, format="%d/%m/%Y", errors="coerce")
    for date_format in ["%Y-%m-%d", "%Y/%m/%d"]:
        dates = dates.fillna(
            pd.to_datetime(values, format=date_format, errors="coerce")
        )
    return dates


def pregunta_01():
    df = pd.read_csv(
        "data/solicitudes_de_credito.csv.gz",
        sep=";",
        index_col=0,
        dtype=str,
        keep_default_na=False,
    )
    columns = list(df.columns)
    columns[8] = "línea_credito"
    df.columns = columns

    for column in TEXT_COLUMNS:
        df[column] = (
            df[column]
            .str.lower()
            .str.replace("-", " ", regex=False)
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
            .replace("", pd.NA)
        )

    df["estrato"] = pd.to_numeric(df["estrato"].str.strip(), errors="coerce")
    df["comuna_ciudadano"] = pd.to_numeric(
        df["comuna_ciudadano"].replace("", pd.NA), errors="coerce"
    )
    df["monto_del_credito"] = pd.to_numeric(
        df["monto_del_credito"]
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.replace(" ", "", regex=False),
        errors="coerce",
    )
    df["fecha_de_beneficio"] = _parse_dates(df["fecha_de_beneficio"])
    df["fecha_de_beneficio"] = df["fecha_de_beneficio"].dt.strftime("%Y-%m-%d")

    required = [column for column in df.columns if column != "comuna_ciudadano"]
    df = df.dropna(subset=required).drop_duplicates()

    df["estrato"] = df["estrato"].astype(int)
    df["monto_del_credito"] = df["monto_del_credito"].astype(int)

    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(
        submission_dir / "solicitudes_de_credito.csv", sep=";", index=False
    )
