import csv
from pathlib import Path

import pandas as pd

from .base import BaseConnector
from ..quality import analyze_pandas_column


def _infer_type(values):
    """Оценить тип по небольшому набору непустых значений."""
    if not values:
        return "TEXT"

    if all(_is_integer(value) for value in values):
        return "INTEGER"

    if all(_is_number(value) for value in values):
        return "REAL"

    return "TEXT"


def _is_integer(value):
    try:
        int(value)
        return True
    except (TypeError, ValueError):
        return False


def _is_number(value):
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False


class CSVConnector(BaseConnector):
    """Потоковый сканер CSV с BOM (UTF-8-SIG)."""

    def scan(self):
        file_path = Path(self.path)
        if not file_path.is_file():
            raise FileNotFoundError(f"CSV-файл не найден: {file_path}")

        # В памяти хранятся только заголовки, счётчик, типовые признаки
        # и максимум пять примеров на колонку, а не весь файл.
        with file_path.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            if not reader.fieldnames:
                raise ValueError(f"CSV-файл пустой или не содержит заголовка: {file_path}")

            names = reader.fieldnames
            samples = {name: [] for name in names}
            type_values = {name: [] for name in names}
            row_count = 0

            for row in reader:
                row_count += 1
                for name in names:
                    value = row.get(name)
                    if value is None:
                        continue
                    value = value.strip()
                    if value == "":
                        continue

                    if len(samples[name]) < 5:
                        samples[name].append(value)
                    # Тип оцениваем по ограниченной выборке, не сохраняя весь столбец.
                    if len(type_values[name]) < 100:
                        type_values[name].append(value)

        # Статистика и поиск персональных данных (модуль quality.py)
        df = pd.read_csv(file_path, encoding="utf-8-sig")

        columns = [
            {
                "name": name,
                "type": _infer_type(type_values[name]),
                "samples": samples[name],
                **analyze_pandas_column(df[name]),
            }
            for name in names
        ]

        return {
            "id": self.source_id,
            "type": "csv",
            "path": self.path,
            "tables": [{
                "name": file_path.name,
                "row_count": row_count,
                "columns": columns,
            }],
        }
