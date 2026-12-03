"""Коннекторы источников метаданных."""

from .csv_connector import CSVConnector
from .sqlite_connector import SQLiteConnector


def get_connector(source):
    """Вернуть коннектор по полю source['type'] из sources.yaml."""
    source_type = str(source.get("type", "")).strip().lower()

    if source_type == "sqlite":
        return SQLiteConnector(source)

    if source_type == "csv":
        return CSVConnector(source)

    raise ValueError(f"Неподдерживаемый тип источника: {source_type!r}")


__all__ = ["get_connector", "SQLiteConnector", "CSVConnector"]
