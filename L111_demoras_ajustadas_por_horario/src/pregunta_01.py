from pathlib import Path

import pandas as pd

FILES = ["hourly_delay_rates.csv", "carrier_adjusted_delays.csv"]


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv("data/flights_by_carrier_day_hour.csv.gz")

    hourly = (
        df.groupby("scheduled_departure_hour", as_index=False)[
            ["operated_flights", "delayed_departure_15_flights"]
        ]
        .sum()
        .set_index("scheduled_departure_hour")
        .reindex(range(24), fill_value=0)
        .reset_index()
    )
    hourly["delay_rate"] = (
        hourly["delayed_departure_15_flights"] / hourly["operated_flights"]
    )
    hourly = hourly[
        [
            "scheduled_departure_hour",
            "operated_flights",
            "delayed_departure_15_flights",
            "delay_rate",
        ]
    ]

    national_rate = hourly.set_index("scheduled_departure_hour")["delay_rate"]

    carrier_hour = (
        df.groupby(["reporting_airline", "scheduled_departure_hour"], as_index=False)[
            ["operated_flights", "delayed_departure_15_flights"]
        ]
        .sum()
    )
    carrier_hour["expected_delayed_flights"] = (
        carrier_hour["operated_flights"]
        * carrier_hour["scheduled_departure_hour"].map(national_rate)
    )

    expected = carrier_hour.groupby("reporting_airline")[
        "expected_delayed_flights"
    ].sum()

    carriers = (
        df.groupby("reporting_airline", as_index=False)[
            ["operated_flights", "delayed_departure_15_flights"]
        ]
        .sum()
        .set_index("reporting_airline")
    )
    carriers["expected_delayed_flights"] = expected
    carriers["delay_rate"] = (
        carriers["delayed_departure_15_flights"] / carriers["operated_flights"]
    )
    carriers["observed_to_expected_ratio"] = (
        carriers["delayed_departure_15_flights"]
        / carriers["expected_delayed_flights"]
    )

    carriers = carriers[carriers["operated_flights"] >= 100000].copy()
    carriers["crude_rank"] = carriers["delay_rate"].rank(
        ascending=False, method="first"
    ).astype(int)
    carriers["adjusted_rank"] = carriers["observed_to_expected_ratio"].rank(
        ascending=False, method="first"
    ).astype(int)

    carriers = (
        carriers.reset_index()
        .sort_values("adjusted_rank")
        .reset_index(drop=True)
    )
    carriers = carriers[
        [
            "reporting_airline",
            "operated_flights",
            "delayed_departure_15_flights",
            "delay_rate",
            "expected_delayed_flights",
            "observed_to_expected_ratio",
            "crude_rank",
            "adjusted_rank",
        ]
    ]

    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)
    hourly.to_csv(submission_dir / "hourly_delay_rates.csv", index=False)
    carriers.to_csv(submission_dir / "carrier_adjusted_delays.csv", index=False)

    return hourly, carriers
