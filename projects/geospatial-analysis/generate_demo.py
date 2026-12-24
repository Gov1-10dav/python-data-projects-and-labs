"""Generate 28 days of fictional observations near the null meridian."""
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent


def generate():
    folder = HERE / "demo-input"
    folder.mkdir(exist_ok=True)
    rng = np.random.default_rng(42)
    for i, date in enumerate(pd.date_range("2025-02-01", periods=28)):
        n = 30 + i // 4 + (16 if date.weekday() < 5 else 0)
        first = rng.random(n) < 0.62
        day = pd.DataFrame({
            "DeviceID": "demo-1",
            "LocalTime": date + pd.to_timedelta(rng.integers(0, 86400, size=n), unit="s"),
            "Latitude": np.where(first, 0.013, -0.009) + rng.normal(0, 0.0015, n),
            "Longitude": np.where(first, -0.016, 0.011) + rng.normal(0, 0.0015, n),
        })
        day.to_parquet(folder / f"geo_{date:%Y-%m-%d}.parquet", index=False)


if __name__ == "__main__":
    generate()
