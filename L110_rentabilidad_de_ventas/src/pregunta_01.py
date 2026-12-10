from pathlib import Path

import pandas as pd

DISCOUNT_BANDS = ["0%", "1%-5%", "6%-10%", "más de 10%"]


def _discount_band(discount):
    if discount == 0:
        return "0%"
    if discount <= 0.05:
        return "1%-5%"
    if discount <= 0.10:
        return "6%-10%"
    return "más de 10%"


def _summarize(group):
    lines = len(group)
    sales = group["Sales"].sum()
    profit = group["Profit"].sum()
    loss_lines = (group["Profit"] < 0).sum()
    lost_profit = -group.loc[group["Profit"] < 0, "Profit"].sum()
    return pd.Series(
        {
            "lines": lines,
            "sales": sales,
            "profit": profit,
            "profit_margin": profit / sales,
            "loss_lines": loss_lines,
            "loss_line_rate": loss_lines / lines,
            "lost_profit": lost_profit,
        }
    )


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv("data/superstore_orders.csv.gz", sep=";", decimal=",")

    summary = _summarize(df).to_frame().T
    summary["orders"] = df["Order ID"].nunique()
    summary = summary[
        [
            "lines",
            "orders",
            "sales",
            "profit",
            "profit_margin",
            "loss_lines",
            "loss_line_rate",
            "lost_profit",
        ]
    ]

    df["discount_band"] = df["Discount"].map(_discount_band)
    discount_summary = (
        df.groupby("discount_band", sort=False)
        .apply(_summarize)
        .reset_index()
    )
    discount_summary["discount_band"] = pd.Categorical(
        discount_summary["discount_band"], categories=DISCOUNT_BANDS, ordered=True
    )
    discount_summary = discount_summary.sort_values("discount_band").reset_index(
        drop=True
    )
    discount_summary = discount_summary[
        [
            "discount_band",
            "lines",
            "sales",
            "profit",
            "profit_margin",
            "loss_line_rate",
            "lost_profit",
        ]
    ]

    segments = (
        df.groupby(["Customer Segment", "Product Category"])
        .apply(_summarize)
        .reset_index()
    )
    segments = segments[segments["lines"] >= 100]
    segments = segments.sort_values("lost_profit", ascending=False).head(5)
    segments = segments[
        [
            "Customer Segment",
            "Product Category",
            "lines",
            "sales",
            "profit",
            "profit_margin",
            "lost_profit",
        ]
    ].reset_index(drop=True)

    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)
    summary.to_csv(submission_dir / "profitability_summary.csv", index=False)
    discount_summary.to_csv(submission_dir / "discount_summary.csv", index=False)
    segments.to_csv(submission_dir / "priority_segments.csv", index=False)

    return summary, discount_summary, segments
