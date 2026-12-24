"""Generate artificial search events with three known peaks."""
from pathlib import Path
import pandas as pd


def synthetic():
    rows = []
    peaks = {(2, 0, "A"): 48, (2, 0, "B"): 42, (6, 1, "C"): 56}
    for day, date in enumerate(pd.date_range("2025-01-01", periods=8)):
        for user in range(12):
            for brand in "ABC":
                n = peaks.get((day, user, brand), 1 + (user + day) % 4)
                row = (f"demo-{user:02}", date, "Paper" if brand != "C" else "Ink",
                       brand, 1, 1 + user % 2)
                rows.extend([row] * n)
    return pd.DataFrame(rows, columns=["SubjectID", "researchdate", "CategoryNameDelivery",
                                       "Brand", "BrandinDelivery", "Weight"])


if __name__ == "__main__":
    path = Path(__file__).parent / "demo-input/events.parquet"
    path.parent.mkdir(exist_ok=True)
    data = synthetic()
    data.to_parquet(path, index=False)
    print(f"{len(data)} synthetic events")
