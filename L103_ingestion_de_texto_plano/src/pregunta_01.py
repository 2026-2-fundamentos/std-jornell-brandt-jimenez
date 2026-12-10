import re

import pandas as pd


def pregunta_01():
    with open("data/clusters_report.txt", encoding="utf-8") as file:
        lines = file.read().splitlines()

    records = []
    current = None
    pattern = re.compile(r"^\s*(\d+)\s+(\d+)\s+([\d,]+)\s*%\s+(.*)$")

    for line in lines:
        match = pattern.match(line)
        if match:
            if current is not None:
                records.append(current)
            current = {
                "cluster": int(match.group(1)),
                "cantidad_de_palabras_clave": int(match.group(2)),
                "porcentaje_de_palabras_clave": float(match.group(3).replace(",", ".")),
                "texto": match.group(4).strip(),
            }
        elif current is not None:
            stripped = line.strip()
            if not stripped:
                records.append(current)
                current = None
            else:
                current["texto"] += " " + stripped
    if current is not None:
        records.append(current)

    for record in records:
        text = re.sub(r"\s+", " ", record["texto"]).strip()
        record["principales_palabras_clave"] = text.rstrip(".").strip()
        del record["texto"]

    return pd.DataFrame(
        records,
        columns=[
            "cluster",
            "cantidad_de_palabras_clave",
            "porcentaje_de_palabras_clave",
            "principales_palabras_clave",
        ],
    )
