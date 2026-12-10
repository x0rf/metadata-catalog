import json
import re
from pathlib import Path


class DataCatalog:
    """
    Каталог метаданных.
    Хранит информацию об источниках, таблицах и колонках.
    """

    def __init__(self):
        self.generated_at = None
        self.sources = []
        self.table_index = {}
        self.column_index = {}
        self._search_engine = None

    def add_source(self, source):
        """Добавляет источник данных в каталог."""
        if not isinstance(source, dict):
            raise TypeError("Источник должен быть словарем")

        if "id" not in source:
            raise ValueError("У источника отсутствует id")

        if "tables" not in source:
            source["tables"] = []

        self.sources.append(source)
        self._search_engine = None
        self.build_indexes()

    def get_schema(self, table_name, source_id=None):
        """Получает схему таблицы по имени."""
        for source in self.sources:
            if source_id is not None and source.get("id") != source_id:
                continue

            for table in source.get("tables", []):
                if table.get("name", "").lower() == table_name.lower():
                    return table

        return None

    @classmethod
    def load_json(cls, file_path):
        """Загружает каталог из JSON-файла."""
        path = Path(file_path)

        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Некорректный формат JSON")

        catalog = cls()
        catalog.generated_at = data.get("generated_at")

        for source in data.get("sources", []):
            catalog.add_source(source)

        return catalog

    def build_indexes(self):
        """Создает индексы таблиц и колонок."""
        self.table_index.clear()
        self.column_index.clear()

        for source in self.sources:
            source_id = source.get("id")

            for table in source.get("tables", []):
                table_name = table.get("name", "")
                words = re.findall(r"[a-zа-яё0-9_]+", table_name.lower())

                for word in words:
                    self.table_index.setdefault(word, set()).add(
                        (source_id, table_name)
                    )

                for column in table.get("columns", []):
                    column_name = column.get("name", "")
                    words = re.findall(r"[a-zа-яё0-9_]+", column_name.lower())

                    for word in words:
                        self.column_index.setdefault(word, set()).add(
                            (source_id, table_name, column_name)
                        )

    def search_tables(self, keyword):
        """Ищет таблицы по ключевым словам."""
        results = set()
        words = re.findall(r"[a-zа-яё0-9_]+", keyword.lower())

        for word in words:
            results.update(self.table_index.get(word, set()))

        return sorted(results)

    def search_columns(self, keyword):
        """Ищет колонки по ключевым словам."""
        results = set()
        words = re.findall(r"[a-zа-яё0-9_]+", keyword.lower())

        for word in words:
            results.update(self.column_index.get(word, set()))

        return sorted(results)

    def _get_search_engine(self):
        if getattr(self, "_search_engine", None) is None:
            from src.search import HybridSearchEngine
            self._search_engine = HybridSearchEngine(self.sources)
        return self._search_engine

    def search_bm25(self, query: str, top_k: int = 10) -> list[dict]:
        """Лексический поиск по ключевым словам (BM25)."""
        return self._get_search_engine().search_bm25(query, top_k=top_k)

    def search_semantic(self, query: str, top_k: int = 10) -> list[dict]:
        """Семантический поиск на эмбеддингах."""
        return self._get_search_engine().search_semantic(query, top_k=top_k)

    def search(self, query: str, top_k: int = 10) -> dict:
        """Гибридный поиск (BM25 + семантика через RRF) в формате ТЗ №2."""
        return self._get_search_engine().search(query, top_k=top_k)
