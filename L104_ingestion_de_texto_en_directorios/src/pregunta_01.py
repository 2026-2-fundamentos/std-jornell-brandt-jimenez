from pathlib import Path

import pandas as pd


def pregunta_01():
    data_dir = Path("data")
    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)

    for split in ["train", "test"]:
        rows = []
        split_dir = data_dir / split
        for target_dir in sorted(path for path in split_dir.iterdir() if path.is_dir()):
            for file in sorted(target_dir.glob("*.txt")):
                phrase = file.read_text(encoding="utf-8").strip()
                rows.append({"phrase": phrase, "target": target_dir.name})
        pd.DataFrame(rows, columns=["phrase", "target"]).to_csv(
            submission_dir / f"{split}_dataset.csv", index=False
        )
