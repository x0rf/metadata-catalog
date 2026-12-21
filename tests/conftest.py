import sqlite3
import pytest


@pytest.fixture
def memory_db():
    """Заглушка-фикстура: чистая база SQLite в памяти на один тест."""
    conn = sqlite3.connect(":memory:")
    yield conn
    conn.close()


@pytest.fixture
def stub_connector_data():
    """Заглушка тестовых данных для проверки логики до подключения реальных источников."""
    return [
        {"id": "1", "name": "Stub Record A"},
        {"id": "2", "name": "Stub Record B"},
    ]