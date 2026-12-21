import sqlite3
import pytest

from src.connectors.csv_connector import CSVConnector
from src.connectors.sqlite_connector import SQLiteConnector


def test_csv_connector_scans_file(tmp_path):
    """Реальный CSVConnector сканирует файл, определяет типы и собирает примеры."""
    csv_file = tmp_path / "records.csv"
    csv_file.write_text(
        "id,name,score\n1,Alpha,10.5\n2,Beta,20.0\n",
        encoding="utf-8",
    )

    source = {
        "id": "test_csv",
        "type": "csv",
        "path": str(csv_file),
    }
    connector = CSVConnector(source)
    result = connector.scan()

    assert result["id"] == "test_csv"
    assert result["type"] == "csv"
    assert result["path"] == str(csv_file)
    assert len(result["tables"]) == 1

    table = result["tables"][0]
    assert table["name"] == "records.csv"
    assert table["row_count"] == 2

    cols_by_name = {col["name"]: col for col in table["columns"]}
    assert cols_by_name["id"]["type"] == "INTEGER"
    assert cols_by_name["name"]["type"] == "TEXT"
    assert cols_by_name["score"]["type"] == "REAL"
    assert cols_by_name["name"]["samples"] == ["Alpha", "Beta"]


def test_csv_connector_missing_file_raises(tmp_path):
    """Реальный CSVConnector кидает FileNotFoundError, если файла нет."""
    missing_file = tmp_path / "no_such_file.csv"
    source = {
        "id": "missing_csv",
        "type": "csv",
        "path": str(missing_file),
    }
    connector = CSVConnector(source)

    with pytest.raises(FileNotFoundError):
        connector.scan()


def test_sqlite_connector_scans_database(tmp_path):
    """Реальный SQLiteConnector сканирует таблицы, счётчик строк и примеры значений."""
    db_file = tmp_path / "test.sqlite"
    with sqlite3.connect(db_file) as conn:
        conn.execute(
            "CREATE TABLE items (id INTEGER PRIMARY KEY, title TEXT, active INTEGER)"
        )
        conn.executemany(
            "INSERT INTO items (id, title, active) VALUES (?, ?, ?)",
            [
                (1, "Alpha", 1),
                (2, "Beta", 0),
                (3, "Gamma", 1),
            ],
        )
        conn.commit()

    source = {
        "id": "test_sqlite",
        "type": "sqlite",
        "path": str(db_file),
    }
    connector = SQLiteConnector(source)
    result = connector.scan()

    assert result["id"] == "test_sqlite"
    assert result["type"] == "sqlite"
    assert result["path"] == str(db_file)
    assert len(result["tables"]) == 1

    table = result["tables"][0]
    assert table["name"] == "items"
    assert table["row_count"] == 3

    cols_by_name = {col["name"]: col for col in table["columns"]}
    assert cols_by_name["title"]["type"] == "TEXT"
    assert cols_by_name["title"]["samples"] == ["Alpha", "Beta", "Gamma"]