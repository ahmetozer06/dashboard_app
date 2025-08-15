from __future__ import annotations
import base64
import io
import json
from typing import Tuple, Optional, Union
import pandas as pd
from pandas.errors import EmptyDataError

from .exceptions import FileTypeError, ValidationError
from .validators import validate_file_size, basic_df_sanity_checks


def _detect_type_from_name(filename: str) -> str:
    lower = filename.lower()
    if lower.endswith(".csv"):
        return "csv"
    if lower.endswith(".json"):
        return "json"
    raise FileTypeError("Sadece .csv ve .json uzantıları destekleniyor.")


def _load_csv(buffer: Union[io.BytesIO, io.StringIO], **kwargs) -> pd.DataFrame:
    try:
        # UTF-8 ağırlıklı; sorunlu dosyalar için errors="replace"
        return pd.read_csv(buffer, **({"encoding": "utf-8", "on_bad_lines": "skip"} | kwargs))
    except EmptyDataError:
        # Boş dosyalarda pandas kendi hatasını atıyor; bunu ValidationError'a çeviriyoruz
        from .exceptions import ValidationError
        raise ValidationError("CSV dosyası boş veya geçersiz: sütun bulunamadı.")


def _load_json(buffer: Union[io.BytesIO, io.StringIO]) -> pd.DataFrame:
    # JSON iki şekilde olabilir:
    # 1) Kayıt listesi  [ {...}, {...} ]
    # 2) Tek kayıt/obj  { "rows": [ ... ] } veya {..}
    data = json.load(buffer)
    if isinstance(data, list):
        return pd.DataFrame(data)
    if isinstance(data, dict):
        # Eğer "rows" anahtarı varsa oradan alalım, yoksa dict'i normalize edelim
        if "rows" in data and isinstance(data["rows"], list):
            return pd.DataFrame(data["rows"])
        return pd.json_normalize(data)
    raise FileTypeError("JSON içeriği beklenen formatta değil.")


def load_file_bytes(raw_bytes: bytes, filename: str, max_upload_mb: int = 10, **csv_kwargs) -> pd.DataFrame:
    """Ham bayt ve dosya adı alır, DF döner. CSV kwargs (delimiter, decimal, etc.) geçilebilir."""
    validate_file_size(raw_bytes, max_upload_mb)
    ftype = _detect_type_from_name(filename)
    if ftype == "csv":
        buffer = io.StringIO(raw_bytes.decode("utf-8", errors="replace"))
        df = _load_csv(buffer, **csv_kwargs)
    elif ftype == "json":
        buffer = io.StringIO(raw_bytes.decode("utf-8", errors="replace"))
        df = _load_json(buffer)
    else:
        raise FileTypeError("Desteklenmeyen dosya türü.")
    basic_df_sanity_checks(df)
    return df


def parse_uploaded_contents(contents: str, filename: str, max_upload_mb: int = 10, **csv_kwargs) -> pd.DataFrame:
    """
    Dash Upload bileşeninden gelen 'contents' alanını çözümler.
    contents -> 'data:<mimetype>;base64,<BASE64DATA>'
    """
    if contents is None:
        raise ValidationError("Yükleme içeriği boş.")
    try:
        header, b64data = contents.split(",", 1)
    except ValueError:
        raise ValidationError("Upload içerik formatı beklenmiyor.")
    raw = base64.b64decode(b64data)
    return load_file_bytes(raw, filename, max_upload_mb=max_upload_mb, **csv_kwargs)