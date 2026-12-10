import pandas as pd


def pregunta_09():
    df = pd.read_csv("data/tbl0.tsv", sep="\t", dtype={"c3": str})
    df["year"] = df["c3"].str[:4]
    return df
