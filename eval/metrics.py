"""Метрики качества ранжирования. Не зависят от поискового движка и модели.

ranked  — список идентификаторов объектов в порядке выдачи ('source.table').
must    — множество объектов, которые поиск обязан найти (оценка 2).
acceptable — связанные объекты, которые не считаются ни попаданием, ни ошибкой (оценка 1).
"""
from __future__ import annotations

import math
from typing import Iterable, Sequence


def drop_neutral(ranked: Sequence[str], acceptable: Iterable[str]) -> list[str]:
    """Убирает из выдачи допустимые объекты: они не должны ни повышать, ни понижать Precision/Recall."""
    neutral = set(acceptable)
    return [r for r in ranked if r not in neutral]


def dedupe(ranked: Sequence[str]) -> list[str]:
    """Оставляет первое вхождение каждого объекта, сохраняя порядок."""
    return list(dict.fromkeys(ranked))


def precision_at_k(ranked: Sequence[str], must: Iterable[str], k: int) -> float:
    must = set(must)
    if k <= 0:
        raise ValueError("k должно быть больше нуля")
    return sum(1 for r in ranked[:k] if r in must) / k


def max_precision_at_k(must: Iterable[str], k: int) -> float:
    """Потолок Precision@K для запроса: нельзя найти больше релевантных, чем их есть."""
    return min(len(set(must)), k) / k


def recall_at_k(ranked: Sequence[str], must: Iterable[str], k: int) -> float:
    must = set(must)
    if not must:
        raise ValueError("Для Recall нужен хотя бы один ожидаемый объект")
    return sum(1 for r in ranked[:k] if r in must) / len(must)


def hit_at_k(ranked: Sequence[str], must: Iterable[str], k: int) -> float:
    must = set(must)
    return 1.0 if any(r in must for r in ranked[:k]) else 0.0


def reciprocal_rank(ranked: Sequence[str], must: Iterable[str]) -> float:
    must = set(must)
    for i, r in enumerate(ranked, start=1):
        if r in must:
            return 1.0 / i
    return 0.0


def ndcg_at_k(ranked: Sequence[str], grades: dict[str, int], k: int) -> float:
    """NDCG@K с градациями релевантности (2 — must, 1 — acceptable, остальное 0)."""
    def dcg(gs: Sequence[int]) -> float:
        return sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(gs))

    gains = [grades.get(r, 0) for r in ranked[:k]]
    ideal = sorted(grades.values(), reverse=True)[:k]
    idcg = dcg(ideal)
    return dcg(gains) / idcg if idcg > 0 else 0.0
