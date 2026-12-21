"""Качественные признаки каталога и подготовка запросов для проверки поиска.

Модуль независим от поискового движка: он не строит BM25/эмбеддинги и
не меняет алгоритм ранжирования. Его функции можно подключить к поиску.
"""
from __future__ import annotations

import re
from typing import Any

# Группы терминов: один смысловой ключ и варианты на русском/английском.
SYNONYM_GROUPS: dict[str, tuple[str, ...]] = {
    "customer": ("customer", "customers", "client", "clients", "клиент", "клиенты", "заказчик", "заказчики"),
    "employee": ("employee", "employees", "staff", "worker", "workers", "сотрудник", "сотрудники", "персонал", "работник"),
    "payment": ("payment", "payments", "платеж", "платежи", "оплата", "оплаты"),
    "transaction": ("transaction", "transactions", "транзакция", "транзакции", "операция", "операции"),
    "email": ("email", "e mail", "mail", "почта", "электронная почта", "адрес электронной почты"),
    "phone": ("phone", "telephone", "tel", "mobile", "телефон", "телефоны", "мобильный", "номер телефона"),
    "invoice": ("invoice", "invoices", "bill", "billing", "счет", "счета", "счет фактура"),
    "salary": ("salary", "wage", "pay", "зарплата", "оклад", "заработная плата"),
    "department": ("department", "division", "отдел", "отделение", "подразделение"),
    "date": ("date", "datetime", "дата", "время", "дата время"),
    "address": ("address", "адрес", "местоположение", "место проживания"),
    "amount": ("amount", "total", "sum", "сумма", "итого", "стоимость"),
}


def normalize_text(value: Any) -> str:
    """Нормализует текст: camelCase, разделители, регистр и пробелы."""
    if value is None:
        return ""
    text = str(value)
    text = re.sub(r"([a-zа-яё0-9])([A-ZА-ЯЁ])", r"\1 \2", text)
    text = text.replace("_", " ").replace("-", " ")
    text = text.lower().replace("ё", "е")
    text = re.sub(r"[^a-zа-я0-9]+", " ", text)
    return " ".join(text.split())


def tokenize(value: Any) -> list[str]:
    return normalize_text(value).split()


# Индекс вариантов строится один раз при импорте модуля.
_TERM_TO_CANONICAL = {
    normalize_text(term): canonical
    for canonical, terms in SYNONYM_GROUPS.items()
    for term in terms
}


def expand_terms(query: str) -> list[str]:
    """Возвращает исходные токены и русско-английские варианты без дублей."""
    normalized = normalize_text(query)
    result = list(tokenize(normalized))
    # Проверяем многословные варианты до отдельных слов.
    for term in sorted(_TERM_TO_CANONICAL, key=len, reverse=True):
        if term in normalized:
            canonical = _TERM_TO_CANONICAL[term]
            result.append(canonical)
            result.extend(SYNONYM_GROUPS[canonical])
    return list(dict.fromkeys(token for item in result for token in tokenize(item)))


def infer_column_labels(column: dict[str, Any]) -> list[str]:
    """Определяет поисковые метки по имени, типу и уже имеющемуся pii_type.

    Это эвристические метки по метаданным, а не подтверждение наличия PII.
    """
    name = normalize_text(column.get("name", ""))
    data_type = normalize_text(column.get("type", ""))
    existing_pii = normalize_text(column.get("pii_type", ""))
    labels: list[str] = []

    if existing_pii in {"email", "phone"}:
        labels.append(existing_pii)
    if any(term in name.split() for term in ("email", "mail")) or "email" in name:
        labels.extend(["email", "pii"])
    if any(term in name.split() for term in ("phone", "telephone", "mobile", "tel", "fax")):
        labels.extend(["phone", "pii"])
    name_tokens = set(name.split())
    if "name" in name_tokens or {"first", "name"} <= name_tokens or {"last", "name"} <= name_tokens or {"full", "name"} <= name_tokens:
        labels.append("person_name")
    if any(term in name.split() for term in ("address", "postalcode")):
        labels.append("address")
    if any(term in name.split() for term in ("birthdate", "hiredate")):
        labels.append("date")
    if any(term in name.split() for term in ("salary", "wage")):
        labels.append("financial")
    if any(term in data_type for term in ("date", "time")):
        labels.append("date")
    return list(dict.fromkeys(labels))


def build_quality_features(catalog: dict[str, Any]) -> list[dict[str, Any]]:
    """Формирует компактные признаки каждой таблицы/колонки для поиска."""
    documents: list[dict[str, Any]] = []
    for source in catalog.get("sources", []) if isinstance(catalog, dict) else []:
        if not isinstance(source, dict):
            continue
        for table in source.get("tables", []) or []:
            if not isinstance(table, dict) or not table.get("name"):
                continue
            columns = []
            for col in table.get("columns", []) or []:
                if not isinstance(col, dict) or not col.get("name"):
                    continue
                columns.append({
                    "name": str(col["name"]),
                    "normalized_name": normalize_text(col["name"]),
                    "type": col.get("type"),
                    "null_count": col.get("null_count"),
                    "unique_count": col.get("unique_count"),
                    "labels": infer_column_labels(col),
                })
            documents.append({
                "source": source.get("id"),
                "table": table["name"],
                "row_count": table.get("row_count"),
                "columns": columns,
            })
    return documents
