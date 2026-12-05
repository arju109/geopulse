"""Runs the data generator on a small sample and checks columns, bounds and commuter peaks."""
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "spark_sedona" / "sample_data" / "pings_real_20000.parquet"


def generate():
    (ROOT / "spark_sedona" / "sample_data").mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, "data_generation/generate_pings.py", "20000", "500"],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, f"generator failed:\n{r.stderr[-1500:]}"
    return pd.read_parquet(OUT)


def test_generator_output():
    df = generate()
    try:
        assert list(df.columns) == ["device_id", "latitude", "longitude", "ping_ts"]
        assert len(df) == 20000
        assert df.latitude.between(23.1, 23.3).all()
        assert df.longitude.between(72.5, 72.8).all()
        hours = df.ping_ts.dt.hour.value_counts()
        morning = sum(hours.get(h, 0) for h in (7, 8, 9))
        midday = sum(hours.get(h, 0) for h in (12, 13, 14))
        assert morning > 2 * midday      # morning commute peak
    finally:
        OUT.unlink(missing_ok=True)