
import json
import re
from pathlib import Path
from typing import Any

import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer


# Локальная многоязычная модель.
# Поддерживает русский и английский языки.
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# Параметр Reciprocal Rank Fusion.
RRF_K = 60


# Небольшой словарь русских и английских синонимов.
SYNONYMS = {
    "клиент": ["клиенты", "customer", "customers", "client"],
    "клиенты": ["клиент", "customer", "customers"],
    "customer": ["клиент", "клиенты", "customers"],
    "платеж": ["платежи", "payment", "payments"],
    "платежи": ["платеж", "payment", "payments"],
    "payment": ["платеж", "платежи", "payments"],
    "сотрудник": ["сотрудники", "employee", "employees"],
    "сотрудники": ["сотрудник", "employee", "employees"],
    "employee": ["сотрудник", "сотрудники", "employees"],
    "почта": ["email", "e-mail", "электронная", "mail"],
    "email": ["почта", "e-mail", "mail"],
    "транзакция": ["транзакции", "transaction", "transactions"],
    "транзакции": ["транзакция", "transaction", "transactions"],
    "заказ": ["заказы", "order", "orders"],
    "заказы": ["заказ", "order", "orders"],
}


def normalize_text(value: Any) -> str:
    """Приводит текст к единому виду."""

    if value is None:
        return ""

    text = str(value).lower().replace("_", " ").replace("-", " ")
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()

    return text


def tokenize(text: str) -> list[str]:
    """Простая токенизация русского и английского текста."""

    return normalize_text(text).split()


def expand_query(query: str) -> list[str]:
    """Добавляет синонимы к поисковому запросу."""

    tokens = tokenize(query)
    expanded = list(tokens)

    for token in tokens:
        expanded.extend(SYNONYMS.get(token, []))

    return list(dict.fromkeys(expanded))


class SearchEngine:
    """
    Поисковый движок каталога данных.

    Поддерживает:
    1. BM25.
    2. Семантический поиск.
    3. Гибридный поиск через RRF.
    """

    def __init__(
        self,
        catalog_path: str = "catalog.json",
        model_name: str = MODEL_NAME,
    ):
        self.catalog_path = Path(catalog_path)
        self.model_name = model_name

        self.documents = []
        self.bm25 = None
        self.embeddings = None

        self.model = None

        self._load_catalog()
        self._build_bm25()
        self._build_semantic_index()

    def _load_catalog(self):
        """Загружает catalog.json и преобразует таблицы в документы."""

        if not self.catalog_path.exists():
            raise FileNotFoundError(
                f"Каталог не найден: {self.catalog_path}"
            )

        with self.catalog_path.open(
            "r", encoding="utf-8"
        ) as file:
            catalog = json.load(file)

        sources = catalog.get("sources", [])

        if not isinstance(sources, list):
            raise ValueError("Поле sources должно быть списком")

        for source in sources:

            if not isinstance(source, dict):
                continue

            source_id = source.get("id", "unknown")
            source_type = source.get("type", "unknown")

            tables = source.get("tables", [])

            if not isinstance(tables, list):
                continue

            for table in tables:

                if not isinstance(table, dict):
                    continue

                table_name = table.get("name")

                if not table_name:
                    continue

                columns = table.get("columns", [])

                if not isinstance(columns, list):
                    columns = []

                valid_columns = [
                    column
                    for column in columns
                    if isinstance(column, dict)
                    and column.get("name")
                ]

                column_names = [
                    str(column["name"])
                    for column in valid_columns
                ]

                column_texts = []

                for column in valid_columns:

                    parts = [
                        str(column.get("name", "")),
                        str(column.get("type", "")),
                        str(column.get("description", "")),
                        str(column.get("comment", "")),
                        str(column.get("pii_type", "")),
                    ]

                    column_texts.append(" ".join(parts))

                table_description = table.get(
                    "description", ""
                )

                # Создаём единый текстовый документ таблицы.
                document_text = " ".join([
                    str(source_id),
                    str(source_type),
                    str(table_name),
                    str(table_description),
                    " ".join(column_texts),
                ])

                self.documents.append({
                    "source": str(source_id),
                    "source_type": str(source_type),
                    "table": str(table_name),
                    "columns": column_names,
                    "text": normalize_text(document_text),
                })

        print(
            f"[INFO] Загружено таблиц: {len(self.documents)}"
        )

    def _build_bm25(self):
        """Создаёт индекс BM25."""

        if not self.documents:
            self.bm25 = None
            return

        tokenized_documents = [
            tokenize(document["text"])
            for document in self.documents
        ]

        self.bm25 = BM25Okapi(tokenized_documents)

        print("[INFO] Индекс BM25 создан")

    def _build_semantic_index(self):
        """Создаёт эмбеддинги каталога локальной моделью."""

        if not self.documents:
            self.embeddings = np.empty((0, 0))
            return

        print(
            f"[INFO] Загружаем модель: {self.model_name}"
        )

        self.model = SentenceTransformer(self.model_name)

        texts = [
            document["text"]
            for document in self.documents
        ]

        self.embeddings = self.model.encode(
            texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=True,
        )

        print("[INFO] Семантический индекс создан")

    def search_bm25(self, query: str, top_k: int = 10):
        """Поиск по ключевым словам."""

        if not query.strip() or self.bm25 is None:
            return []

        tokens = expand_query(query)

        scores = self.bm25.get_scores(tokens)

        indices = sorted(
            range(len(scores)),
            key=lambda index: scores[index],
            reverse=True,
        )

        results = []

        for index in indices:

            score = float(scores[index])

            if score <= 0:
                continue

            document = self.documents[index]

            results.append({
                **document,
                "bm25_score": score,
                "matched_by": ["bm25"],
            })

            if len(results) >= top_k:
                break

        return results

    def search_semantic(self, query: str, top_k: int = 10):
        """Поиск по смыслу через cosine similarity."""

        if not query.strip() or not self.documents:
            return []

        query_embedding = self.model.encode(
            [query],
            normalize_embeddings=True,
            convert_to_numpy=True,
        )[0]

        # Векторы нормализованы, поэтому dot product
        # эквивалентен cosine similarity.
        scores = self.embeddings @ query_embedding

        indices = np.argsort(scores)[::-1]

        results = []

        for index in indices[:top_k]:

            document = self.documents[int(index)]

            results.append({
                **document,
                "semantic_score": float(scores[index]),
                "matched_by": ["semantic"],
            })

        return results

    def search(self, query: str, top_k: int = 10):
        """
        Основной интерфейс гибридного поиска.

        Возвращает единый JSON-совместимый словарь.
        """

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Поисковый запрос не должен быть пустым")

        if top_k < 1:
            raise ValueError("top_k должен быть больше нуля")

        bm25_results = self.search_bm25(query, top_k)
        semantic_results = self.search_semantic(query, top_k)

        # Объединяем результаты по идентификатору документа.
        combined = {}

        for method, results in [
            ("bm25", bm25_results),
            ("semantic", semantic_results),
        ]:

            for rank, result in enumerate(results, start=1):

                key = (
                    result["source"],
                    result["table"],
                )

                if key not in combined:

                    combined[key] = {
                        "source": result["source"],
                        "table": result["table"],
                        "columns": result["columns"],
                        "score": 0.0,
                        "matched_by": [],
                        "bm25_score": 0.0,
                        "semantic_score": 0.0,
                    }

                item = combined[key]

                item["score"] += 1.0 / (RRF_K + rank)

                if method not in item["matched_by"]:
                    item["matched_by"].append(method)

                if method == "bm25":
                    item["bm25_score"] = result["bm25_score"]

                if method == "semantic":
                    item["semantic_score"] = result[
                        "semantic_score"
                    ]

        # Нормализуем RRF в диапазон от 0 до 1.
        max_rrf_score = 2.0 / (RRF_K + 1)

        results = []

        for item in combined.values():

            item["score"] = round(
                item["score"] / max_rrf_score,
                4,
            )

            item["bm25_score"] = round(
                item["bm25_score"], 4
            )

            item["semantic_score"] = round(
                item["semantic_score"], 4
            )

            results.append(item)

        results.sort(
            key=lambda item: item["score"],
            reverse=True,
        )

        return {
            "query": query,
            "results": results[:top_k],
        }
