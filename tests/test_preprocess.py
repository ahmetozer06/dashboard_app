from pathlib import Path
import pandas as pd

from src.core.data_io import load_file_bytes
from src.core.preprocess import preprocess_dataframe, detect_date_column

BASE = Path(__file__).resolve().parents[1]
SAMPLES = BASE / "data" / "samples"

def _load_samples_csv():
    raw = (SAMPLES / "sales.csv").read_bytes()
    return load_file_bytes(raw, "sales.csv", max_upload_mb=1)

def test_detect_date_column():
    df = _load_samples_csv()
    col = detect_date_column(df, ["date", "tarih", "timestamp"])
    assert col == "date"

def test_preprocess_basic_pipeline():
    df = _load_samples_csv()
    df2, date_col = preprocess_dataframe(df)
    assert date_col == "date"
    # date datetime olmalı
    assert pd.api.types.is_datetime64_any_dtype(df2[date_col])
    # total olmalı ve ilk satır 10 * 12.5 = 125
    assert "total" in df2.columns
    assert df2.loc[0, "total"] == 10 * 12.5

def test_idempotent():
    df = _load_samples_csv()
    df2, _ = preprocess_dataframe(df)
    df3, _ = preprocess_dataframe(df2)  # tekrar uygula
    pd.testing.assert_frame_equal(df2.reset_index(drop=True), df3.reset_index(drop=True))