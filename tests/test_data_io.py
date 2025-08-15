from pathlib import Path
import pandas as pd
import pytest

from src.core.data_io import load_file_bytes
from src.core.exceptions import ValidationError, FileTypeError

BASE = Path(__file__).resolve().parents[1]
SAMPLES = BASE / "data" / "samples"

def test_load_csv_ok():
    raw = (SAMPLES / "sales.csv").read_bytes()
    df = load_file_bytes(raw, "sales.csv", max_upload_mb=1)
    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    assert set(["date","region","product","quantity","price"]).issubset(df.columns)

def test_load_json_ok():
    raw = (SAMPLES / "sales.json").read_bytes()
    df = load_file_bytes(raw, "sales.json", max_upload_mb=1)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 4

def test_oversized_file_rejected(tmp_path):
    big = b"x" * (2 * 1024 * 1024)  # 2 MB
    with pytest.raises(ValidationError):
        load_file_bytes(big, "big.csv", max_upload_mb=1)

def test_unsupported_extension():
    with pytest.raises(FileTypeError):
        load_file_bytes(b"abc", "data.xlsx", max_upload_mb=1)

def test_empty_csv_rejected(tmp_path):
    p = tmp_path / "empty.csv"
    p.write_text("")
    with pytest.raises(ValidationError):
        load_file_bytes(p.read_bytes(), "empty.csv", max_upload_mb=1)