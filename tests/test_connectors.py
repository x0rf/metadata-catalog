import csv
from pathlib import Path


def stub_connector_fetch(source_name: str, rows: list[dict]) -> list[dict]:
    """Заглушка коннектора для изолированной проверки логики."""
    if not source_name:
        return []
    return rows


def load_csv_rows(csv_path: Path) -> list[dict]:
    """Читает CSV-файл; если файла нет, возвращает пустой список."""
    if not csv_path.exists():
        return []
    with csv_path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_stub_connector_with_data(stub_connector_data):
    """День 1: заглушка возвращает ожидаемые записи."""
    result = stub_connector_fetch("stub_source", stub_connector_data)
    assert len(result) == 2
    assert result[0]["name"] == "Stub Record A"


def test_stub_connector_empty_source(stub_connector_data):
    """День 1: пустое имя источника возвращает пустой список."""
    assert stub_connector_fetch("", stub_connector_data) == []


def test_temp_csv_connector(tmp_path, stub_connector_data):
    """День 2: запись и чтение временного CSV через tmp_path."""
    temp_csv = tmp_path / "temp_records.csv"
    with temp_csv.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["id", "name"])
        writer.writeheader()
        writer.writerows(stub_connector_data)

    rows = load_csv_rows(temp_csv)
    assert len(rows) == 2
    assert rows[0]["id"] == "1"
    assert rows[1]["name"] == "Stub Record B"


def test_missing_csv_file_handled_gracefully(tmp_path):
    """День 2: несуществующий CSV не роняет выполнение."""
    missing_csv = tmp_path / "no_such_file.csv"
    assert load_csv_rows(missing_csv) == []


def test_sqlite_in_memory(memory_db):
    """День 2: проверка работы с базой SQLite в памяти (:memory:)."""
    memory_db.execute(
        "CREATE TABLE items (id INTEGER PRIMARY KEY, title TEXT, active INTEGER)"
    )
    memory_db.executemany(
        "INSERT INTO items (id, title, active) VALUES (?, ?, ?)",
        [
            (1, "Alpha", 1),
            (2, "Beta", 0),
            (3, "Gamma", 1),
        ],
    )
    memory_db.commit()

    total_rows = memory_db.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    active_rows = memory_db.execute(
        "SELECT title FROM items WHERE active = 1 ORDER BY id"
    ).fetchall()

    assert total_rows == 3
    assert [row[0] for row in active_rows] == ["Alpha", "Gamma"]