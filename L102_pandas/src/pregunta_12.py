import pandas as pd


def pregunta_12():
    df = pd.read_csv("data/tbl2.tsv", sep="\t")
    result = (
        df.groupby("c0")
        .apply(
            lambda group: ",".join(
                sorted(f"{row.c5a}:{row.c5b}" for row in group.itertuples())
            )
        )
        .reset_index(name="c5")
    )
    return result
