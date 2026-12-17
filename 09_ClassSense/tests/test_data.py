from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PRIMARY = ROOT / "data/processed/reference_hourly_energy.csv"

def test_primary_file_exists():
    assert PRIMARY.exists(), PRIMARY

def test_primary_is_not_secretly_synthetic():
    frame = pd.read_csv(PRIMARY)
    if "data_origin" in frame.columns and len(frame):
        assert not frame["data_origin"].astype(str).str.contains("synthetic", case=False).any()
