import json
from pathlib import Path

import pytest

from eval import metrics as M

ROOT = Path(__file__).resolve().parent.parent


def test_precision_and_recall_basic():
    ranked = ["a", "b", "c", "d", "e"]
    assert M.precision_at_k(ranked, {"a", "c"}, 5) == pytest.approx(0.4)
    assert M.recall_at_k(ranked, {"a", "c"}, 5) == 1.0
    assert M.recall_at_k(ranked, {"a", "z"}, 5) == 0.5


def test_cut_at_k():
    assert M.recall_at_k(["x", "y", "a"], {"a"}, 2) == 0.0
    assert M.recall_at_k(["x", "y", "a"], {"a"}, 3) == 1.0


def test_acceptable_items_are_neutral():
    ranked = ["ok1", "a", "ok2", "b"]
    strict = M.drop_neutral(ranked, {"ok1", "ok2"})
    assert strict == ["a", "b"]
    assert M.precision_at_k(strict, {"a"}, 2) == 0.5


def test_reciprocal_rank_and_hit():
    assert M.reciprocal_rank(["x", "a"], {"a"}) == 0.5
    assert M.reciprocal_rank(["x"], {"a"}) == 0.0
    assert M.hit_at_k(["x", "a"], {"a"}, 1) == 0.0
    assert M.hit_at_k(["x", "a"], {"a"}, 2) == 1.0


def test_ndcg_perfect_and_worse_order():
    grades = {"a": 2, "b": 1}
    assert M.ndcg_at_k(["a", "b"], grades, 5) == pytest.approx(1.0)
    assert M.ndcg_at_k(["b", "a"], grades, 5) < 1.0
    assert M.ndcg_at_k(["x", "y"], grades, 5) == 0.0


def test_max_precision_ceiling():
    assert M.max_precision_at_k({"a", "b"}, 5) == pytest.approx(0.4)
    assert M.max_precision_at_k({"a", "b", "c", "d", "e", "f"}, 5) == 1.0


def test_queries_file_is_valid_and_consistent_with_catalog():
    data = json.loads((ROOT / "eval" / "queries.json").read_text(encoding="utf-8"))
    queries = data["queries"]
    assert len([q for q in queries if q["must"]]) >= 15
    ids = [q["id"] for q in queries]
    assert len(ids) == len(set(ids))

    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    known = {f"{s['id']}.{t['name']}" for s in catalog["sources"] for t in s["tables"]}
    for q in queries:
        for obj in q["must"] + q["acceptable"]:
            assert obj in known, f"{q['id']}: нет объекта {obj} в catalog.json"
        assert not set(q["must"]) & set(q["acceptable"])
