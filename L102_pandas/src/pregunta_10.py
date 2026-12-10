import pandas as pd


def pregunta_10():
    df = pd.read_csv("data/tbl0.tsv", sep="\t")
    result = (
        df.groupby("c1")["c2"]
        .apply(lambda values: ":".join(str(value) for value in sorted(values)))
        .to_frame("c2")
    )
    return result
