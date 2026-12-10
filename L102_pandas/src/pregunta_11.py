import pandas as pd


def pregunta_11():
    df = pd.read_csv("data/tbl1.tsv", sep="\t")
    result = (
        df.groupby("c0")["c4"]
        .apply(lambda values: ",".join(sorted(values)))
        .reset_index()
    )
    return result
