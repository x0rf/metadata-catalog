from __future__ import annotations

import re
from typing import Any
import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_REGEX = re.compile(r"^\+?[\d\s\-\(\)]{7,20}$")
DATE_REGEX = re.compile(r"^\d{4}-\d{2}-\d{2}")  # даты вида 2017-12-25 не считаем телефонами


def detect_pii_from_values(values: list[Any], col_name: str = "") -> str | None:
    """Определяет тип персональных данных (email / phone) по примерам значений."""
    clean_vals = [str(v).strip() for v in values if v is not None and str(v).strip() != ""]
    if not clean_vals:
        return None

    # Проверка на Email (простая проверка на '@' + валидация форматом)
    email_hits = sum(1 for v in clean_vals if "@" in v and EMAIL_REGEX.match(v))
    if email_hits / len(clean_vals) >= 0.5:
        return "email"

    # Проверка на телефон (исключаем обычные числа/ID с точкой или слишком короткие)
    phone_hits = 0
    for v in clean_vals:
        if DATE_REGEX.match(v):
            continue
        digits_only = re.sub(r"\D", "", v)
        if 7 <= len(digits_only) <= 15 and PHONE_REGEX.match(v):
            phone_hits += 1

    if phone_hits / len(clean_vals) >= 0.7:
        # Дополнительная защита, чтобы не помечать обычные числовые ID как телефон
        name_lower = col_name.lower()
        if any(k in name_lower for k in ("phone", "tel", "mobile", "тел")) or not clean_vals[0].isdigit():
            return "phone"

    return None


def _to_json_safe(val: Any) -> Any:
    """Приводит типы NumPy/Pandas к стандартным типам Python для JSON."""
    if pd.isna(val):
        return None
    if hasattr(val, "item"):
        return val.item()
    return val


def analyze_pandas_column(series: pd.Series) -> dict[str, Any]:
    """Собирает статистику и PII для колонки Pandas DataFrame (CSV / Parquet)."""
    null_count = int(series.isnull().sum())
    unique_count = int(series.nunique(dropna=True))

    non_null = series.dropna()
    min_val = None
    max_val = None

    if not non_null.empty:
        try:
            min_val = _to_json_safe(non_null.min())
            max_val = _to_json_safe(non_null.max())
        except TypeError:
            # Если в колонке смешанные несравнимые типы
            min_val = str(non_null.astype(str).min())
            max_val = str(non_null.astype(str).max())

    sample_list = non_null.head(50).tolist()
    pii_type = detect_pii_from_values(sample_list, col_name=str(series.name))

    return {
        "null_count": null_count,
        "unique_count": unique_count,
        "min": min_val,
        "max": max_val,
        "pii_type": pii_type,
    }


def analyze_sql_column(conn: Connection, table_name: str, col_name: str) -> dict[str, Any]:
    """Собирает статистику и PII для колонки SQL-таблицы без выгрузки всей таблицы в память."""
    q_table = f'"{table_name}"'
    q_col = f'"{col_name}"'

    stats_query = text(f"""
        SELECT
            COUNT(*) - COUNT({q_col}) AS null_count,
            COUNT(DISTINCT {q_col}) AS unique_count,
            MIN({q_col}) AS min_val,
            MAX({q_col}) AS max_val
        FROM {q_table}
    """)
    row = conn.execute(stats_query).mappings().first()

    sample_query = text(f"""
        SELECT {q_col}
        FROM {q_table}
        WHERE {q_col} IS NOT NULL
        LIMIT 50
    """)
    samples = [r[0] for r in conn.execute(sample_query).fetchall()]
    pii_type = detect_pii_from_values(samples, col_name=col_name)

    return {
        "null_count": int(row["null_count"]) if row else 0,
        "unique_count": int(row["unique_count"]) if row else 0,
        "min": row["min_val"] if row else None,
        "max": row["max_val"] if row else None,
        "pii_type": pii_type,
    }
