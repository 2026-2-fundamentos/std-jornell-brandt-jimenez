from pathlib import Path

import numpy as np
import pandas as pd

CHANNELS = {"letter": "letter", "web": "web"}
DAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


def _business_days(start, end):
    return np.busday_count(
        (start + pd.Timedelta(days=1)).values.astype("datetime64[D]"),
        (end + pd.Timedelta(days=1)).values.astype("datetime64[D]"),
    )


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    frames = []
    for channel, label in CHANNELS.items():
        df = pd.read_csv(f"data/historical_requests_{channel}.csv.gz")
        df = df.drop_duplicates()
        df["channel"] = label
        frames.append(df)

    df = pd.concat(frames, ignore_index=True)
    df["in_date"] = pd.to_datetime(df["in_date"])
    df["out_date"] = pd.to_datetime(df["out_date"], errors="coerce")

    answered = df["out_date"].notna()
    df["calendar_days"] = (df["out_date"] - df["in_date"]).dt.days
    df["business_days"] = np.nan
    df.loc[answered, "business_days"] = _business_days(
        df.loc[answered, "in_date"], df.loc[answered, "out_date"]
    )
    df["on_time"] = (df["business_days"] <= 15).fillna(False)
    df["year"] = df["in_date"].dt.year

    answered_df = df[answered]

    channel_summary = pd.DataFrame(
        {
            "requests": df.groupby("channel").size(),
            "answered": answered_df.groupby("channel").size(),
            "pending": df.groupby("channel")["out_date"].apply(lambda s: s.isna().sum()),
            "median_business_days": answered_df.groupby("channel")[
                "business_days"
            ].median(),
            "on_time_rate": df.groupby("channel")["on_time"].mean(),
        }
    )
    channel_summary = channel_summary.sort_index().reset_index()

    yearly_summary = pd.DataFrame(
        {
            "requests": df.groupby(["year", "channel"]).size(),
            "pending": df.groupby(["year", "channel"])["out_date"].apply(
                lambda s: s.isna().sum()
            ),
            "on_time_rate": df.groupby(["year", "channel"])["on_time"].mean(),
        }
    )
    yearly_summary = yearly_summary.sort_index().reset_index()

    entry_day_summary = pd.DataFrame(
        {
            "requests": df.groupby("day_name").size(),
            "median_calendar_days": answered_df.groupby("day_name")[
                "calendar_days"
            ].median(),
            "median_business_days": answered_df.groupby("day_name")[
                "business_days"
            ].median(),
        }
    )
    entry_day_summary = (
        entry_day_summary.reindex(DAY_ORDER).reset_index().rename(
            columns={"index": "day_name"}
        )
    )
    entry_day_summary = entry_day_summary[
        [
            "day_name",
            "requests",
            "median_calendar_days",
            "median_business_days",
        ]
    ]

    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)
    channel_summary.to_csv(submission_dir / "channel_summary.csv", index=False)
    yearly_summary.to_csv(submission_dir / "yearly_summary.csv", index=False)
    entry_day_summary.to_csv(
        submission_dir / "entry_day_summary.csv", index=False
    )

    return channel_summary, yearly_summary, entry_day_summary
