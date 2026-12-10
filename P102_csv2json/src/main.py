import csv
import json
from pathlib import Path


def main():
    with open("data/drivers.csv", encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    records = [
        {
            "driverId": row["driverId"],
            "name": row["name"],
            "certified": row["certified"],
            "wage-plan": row["wage-plan"],
        }
        for row in rows
    ]

    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)
    with open(submission_dir / "drivers.json", "w", encoding="utf-8") as file:
        json.dump(records, file, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
