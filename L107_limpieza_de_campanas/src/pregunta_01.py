from pathlib import Path

import pandas as pd

MONTHS = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}


def _load() -> pd.DataFrame:
    files = sorted(Path("data").glob("bank-marketing-campaing-*.csv.gz"))
    frames = [pd.read_csv(file) for file in files]
    df = pd.concat(frames, ignore_index=True)
    return df.drop(columns=["Unnamed: 0"], errors="ignore")


def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    df = _load()

    client = pd.DataFrame(
        {
            "client_id": df["client_id"].astype(int),
            "age": df["age"].astype(int),
            "job": df["job"].str.replace(".", "", regex=False).str.replace(
                "-", "_", regex=False
            ),
            "marital": df["marital"],
            "education": df["education"]
            .str.replace(".", "_", regex=False)
            .replace("unknown", pd.NA),
            "credit_default": (df["credit_default"] == "yes").astype(int),
            "mortgage": (df["mortgage"] == "yes").astype(int),
        }
    )

    months = df["month"].str.lower().str[:3].map(MONTHS)
    last_contact_date = (
        "2022-"
        + months.astype(str).str.zfill(2)
        + "-"
        + df["day"].astype(int).astype(str).str.zfill(2)
    )

    campaign = pd.DataFrame(
        {
            "client_id": df["client_id"].astype(int),
            "number_contacts": df["number_contacts"].astype(int),
            "contact_duration": df["contact_duration"].astype(int),
            "previous_campaign_contacts": df["previous_campaign_contacts"].astype(int),
            "previous_outcome": (df["previous_outcome"] == "success").astype(int),
            "campaign_outcome": (df["campaign_outcome"] == "yes").astype(int),
            "last_contact_date": last_contact_date,
        }
    )

    economics = pd.DataFrame(
        {
            "client_id": df["client_id"].astype(int),
            "cons_price_idx": df["cons_price_idx"],
            "euribor_three_months": df["euribor_three_months"],
        }
    )

    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)
    client.to_csv(submission_dir / "client.csv", index=False)
    campaign.to_csv(submission_dir / "campaign.csv", index=False)
    economics.to_csv(submission_dir / "economics.csv", index=False)

    return client, campaign, economics
