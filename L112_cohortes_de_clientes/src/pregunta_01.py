from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


def build_cohort_analysis() -> pd.DataFrame:
    df = pd.read_csv("data/sales.csv.gz")
    df["OrderDate"] = pd.to_datetime(df["OrderDate"])
    df["order_month"] = df["OrderDate"].dt.to_period("M")

    first_purchase = df.groupby("CustomerID")["order_month"].min()
    df["cohort"] = df["CustomerID"].map(first_purchase)
    df["period_index"] = (
        df["order_month"].astype("int64") - df["cohort"].astype("int64")
    )
    df["cohort_month"] = df["cohort"].astype(str)

    grouped = (
        df.groupby(["cohort_month", "period_index"])["CustomerID"]
        .nunique()
        .reset_index(name="active_customers")
    )
    cohort_sizes = df.groupby("cohort_month")["CustomerID"].nunique()
    grouped["cohort_size"] = grouped["cohort_month"].map(cohort_sizes)
    grouped["retention_rate"] = grouped["active_customers"] / grouped["cohort_size"]
    grouped = grouped.sort_values(["cohort_month", "period_index"]).reset_index(
        drop=True
    )
    grouped = grouped[
        [
            "cohort_month",
            "period_index",
            "active_customers",
            "cohort_size",
            "retention_rate",
        ]
    ]

    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)
    grouped.to_csv(submission_dir / "cohort_retention.csv", index=False)

    pivot = grouped.pivot(
        index="cohort_month", columns="period_index", values="retention_rate"
    )
    fig, ax = plt.subplots(figsize=(10, 6))
    image = ax.imshow(pivot.values, aspect="auto", cmap="YlGnBu")
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index)
    ax.set_xlabel("period_index")
    ax.set_ylabel("cohort_month")
    ax.set_title("Retención de clientes por cohorte")
    fig.colorbar(image, ax=ax, label="retention_rate")

    for row in range(pivot.shape[0]):
        for column in range(pivot.shape[1]):
            value = pivot.values[row, column]
            if pd.notna(value):
                ax.text(
                    column,
                    row,
                    f"{value:.0%}",
                    ha="center",
                    va="center",
                    fontsize=8,
                )

    fig.tight_layout()
    fig.savefig(submission_dir / "cohort_retention_heatmap.png", dpi=100)
    plt.close(fig)

    return grouped
