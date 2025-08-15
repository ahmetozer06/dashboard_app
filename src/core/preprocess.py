from __future__ import annotations
from typing import Iterable, Optional, Tuple
import pandas as pd
from dateutil import parser as dateparser

from .exceptions import ValidationError

def detect_date_column(df: pd.DataFrame, candidates: Iterable[str]) -> Optional[str]:
    """
    Aday adlar üzerinden tarih kolonunu bulur (case-insensitive).
    Örn: ["date", "tarih", "timestamp"]
    """
    cols_lower = {c.lower(): c for c in df.columns}
    for cand in candidates:
        key = cand.lower()
        if key in cols_lower:
            return cols_lower[key]
    # Aday yoksa: isiminde date/tarih/time geçen ilk kolon
    for c in df.columns:
        cl = c.lower()
        if "date" in cl or "tarih" in cl or "time" in cl:
            return c
    return None

def to_datetime_safe(series: pd.Series) -> pd.Series:
    """
    Esnek tarih parse: önce pandas to_datetime, kalanları dateutil ile dener.
    """
    s = pd.to_datetime(series, errors="coerce", utc=False, infer_datetime_format=True)
    if s.notna().any() and s.isna().any():
        def parse_or_na(x):
            if pd.isna(x):
                return pd.NaT
            try:
                return pd.to_datetime(dateparser.parse(str(x)))
            except Exception:
                return pd.NaT
        s = s.where(s.notna(), series.apply(parse_or_na))
    return s

def coerce_numeric_columns(df: pd.DataFrame, exclude: Iterable[str] = ()) -> pd.DataFrame:
    """
    Sayısal görünümlü kolonları numerik yapar. exclude listesinde olanları atlar.
    """
    new_df = df.copy()
    for c in new_df.columns:
        if c in exclude:
            continue
        if new_df[c].dtype == object:
            sample = new_df[c].dropna().astype(str).head(20)
            if not sample.empty and sample.map(lambda x: all(ch.isdigit() or ch in ",. -+" for ch in x)).all():
                new_df[c] = (
                    new_df[c].astype(str)
                    .str.replace("\u00A0", " ", regex=False)  # NBSP
                    .str.replace(",", ".", regex=False)       # 1,23 -> 1.23
                )
        new_df[c] = pd.to_numeric(new_df[c], errors="ignore")
    return new_df

def add_total_column(df: pd.DataFrame,
                     quantity_col: str = "quantity",
                     price_col: str = "price",
                     total_col: str = "total") -> pd.DataFrame:
    """
    total = quantity * price; varsa üzerine yazmaz.
    """
    new_df = df.copy()
    if total_col in new_df.columns:
        return new_df
    if quantity_col in new_df.columns and price_col in new_df.columns:
        q = pd.to_numeric(new_df[quantity_col], errors="coerce")
        p = pd.to_numeric(new_df[price_col], errors="coerce")
        new_df[total_col] = q * p
    return new_df

def preprocess_dataframe(df: pd.DataFrame,
                         date_candidates: Iterable[str] = ("date", "tarih", "timestamp"),
                         quantity_col: str = "quantity",
                         price_col: str = "price",
                         total_col: str = "total") -> Tuple[pd.DataFrame, Optional[str]]:
    """
    Temel ön işleme:
      1) Tarih kolonunu tespit et ve datetime'a çevir
      2) Sayısal kolonları numerik yap
      3) total türet
    Dönüş: (işlenmiş_df, kullanılan_tarih_kolonu_adi veya None)
    """
    if df is None or df.empty:
        raise ValidationError("Ön işleme için geçersiz veya boş DataFrame.")

    new_df = df.copy()

    # 1) Tarih kolonunu tespit ve parse
    date_col = detect_date_column(new_df, date_candidates)
    if date_col:
        new_df[date_col] = to_datetime_safe(new_df[date_col])

    # 2) Sayısal kolonlar
    new_df = coerce_numeric_columns(new_df, exclude=(date_col,) if date_col else ())

    # 3) total
    new_df = add_total_column(new_df, quantity_col=quantity_col, price_col=price_col, total_col=total_col)

    return new_df, date_col