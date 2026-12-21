from __future__ import annotations

from typing import Any


def _clean_text(value: Any) -> str:
    if value is None:
        return ""
    return " ".join(str(value).split())


def table_to_text(
    source: dict[str, Any],
    table: dict[str, Any],
    max_samples: int = 3,
) -> str:
    """Превращает метаданные таблицы и её колонок в единый текст для поиска."""
    source_id = _clean_text(source.get("id", ""))
    source_type = _clean_text(source.get("type", ""))
    table_name = _clean_text(table.get("name", ""))
    row_count = table.get("row_count")
    table_desc = _clean_text(table.get("description") or table.get("comment"))

    parts: list[str] = []
    if source_id or source_type:
        parts.append(f"source {source_id} {source_type}".strip())
    if table_name:
        parts.append(f"table {table_name}")
    if row_count is not None:
        parts.append(f"rows {_clean_text(row_count)}")
    if table_desc:
        parts.append(f"description {table_desc}")

    columns = table.get("columns") or []
    for col in columns:
        if not isinstance(col, dict):
            continue
        col_name = _clean_text(col.get("name"))
        if not col_name:
            continue

        col_type = _clean_text(col.get("type"))
        pii_type = _clean_text(col.get("pii_type"))
        col_desc = _clean_text(col.get("description") or col.get("comment"))

        raw_samples = col.get("samples") or []
        samples: list[str] = []
        for s in raw_samples:
            cleaned = _clean_text(s)
            if cleaned:
                samples.append(cleaned)
            if len(samples) >= max_samples:
                break

        col_parts = [f"column {col_name}"]
        if col_type:
            col_parts.append(col_type)
        if pii_type:
            col_parts.append(f"pii {pii_type}")
        if col_desc:
            col_parts.append(f"desc {col_desc}")
        if samples:
            col_parts.append("examples " + " ".join(samples))

        parts.append(" ".join(col_parts))

    return " | ".join(parts)


def adapt_sources_to_documents(
    sources: list[dict[str, Any]],
    max_samples: int = 3,
) -> list[dict[str, Any]]:
    """Приводит список источников/таблиц/колонок к единому формату поисковых объектов."""
    documents: list[dict[str, Any]] = []

    for source in sources or []:
        if not isinstance(source, dict):
            continue
        source_id = _clean_text(source.get("id", ""))
        source_type = _clean_text(source.get("type", ""))

        for table in source.get("tables") or []:
            if not isinstance(table, dict):
                continue
            table_name = _clean_text(table.get("name", ""))
            if not table_name:
                continue

            columns = table.get("columns") or []
            col_names = [
                _clean_text(c.get("name"))
                for c in columns
                if isinstance(c, dict) and _clean_text(c.get("name"))
            ]

            documents.append({
                "id": f"{source_id}:{table_name}",
                "source": source_id,
                "source_type": source_type,
                "table": table_name,
                "row_count": table.get("row_count"),
                "columns": col_names,
                "text": table_to_text(source, table, max_samples=max_samples),
            })

    return documents