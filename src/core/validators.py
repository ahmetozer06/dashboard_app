from __future__ import annotations
import pandas as pd
from .exceptions import ValidationError

def validate_file_size(raw_bytes: bytes, max_mb: int) -> None:
    """Ham bayt boyutunu MB cinsinden kontrol eder."""
    size_mb = len(raw_bytes) / (1024 * 1024)
    if size_mb > max_mb:
        raise ValidationError(
            f"Yüklenen dosya çok büyük: {size_mb:.2f} MB (limit {max_mb} MB)."
        )

def validate_non_empty_df(df: pd.DataFrame) -> None:
    """DF boş mu, tip doğru mu kontrol eder."""
    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        raise ValidationError("Yüklenen veriden boş veya geçersiz DataFrame elde edildi.")

def validate_no_all_null_columns(df: pd.DataFrame) -> None:
    """Tamamen NaN olan sütunları reddeder."""
    all_null_cols = [c for c in df.columns if df[c].isna().all()]
    if all_null_cols:
        raise ValidationError(f"Tamamen boş sütun(lar) bulundu: {all_null_cols}")

def basic_df_sanity_checks(df: pd.DataFrame) -> None:
    """
    Temel kalite kontrolleri:
      - DF boş değil
      - Çok geniş tablo değil (örnek limit: 500 sütun)
      - Tamamen NaN sütun yok
    """
    validate_non_empty_df(df)
    if df.shape[1] > 500:
        raise ValidationError(f"Çok fazla sütun: {df.shape[1]} (500+ sütun desteklenmiyor).")
    validate_no_all_null_columns(df)