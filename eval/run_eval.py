"""Сравнение BM25, семантического и гибридного поиска на наборе eval/queries.json.

Запуск из корня репозитория:
    python -m eval.run_eval                       # движок src/search_engine.py (его использует search.py)
    python -m eval.run_eval --engine hybrid       # движок src/search.py (через DataCatalog)
    python -m eval.run_eval -k 5 --methods bm25   # только BM25, без загрузки модели

Результаты: eval/results_<engine>.json и eval/results_<engine>.md
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from statistics import mean

from eval import metrics as M

ROOT = Path(__file__).resolve().parent.parent
METHODS = ("bm25", "semantic", "hybrid")


def load_queries(path: Path) -> tuple[dict, list[dict]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("_meta", {}), data["queries"]


def build_engine(kind: str, catalog_path: Path, need_semantic: bool):
    if kind == "search_engine":
        from src.search_engine import SearchEngine
        return SearchEngine(catalog_path=str(catalog_path))
    if kind == "hybrid":
        from src.search import HybridSearchEngine
        sources = json.loads(catalog_path.read_text(encoding="utf-8"))["sources"]
        return HybridSearchEngine(sources)
    raise ValueError(f"Неизвестный движок: {kind}")


def run_method(engine, method: str, query: str, pool: int) -> list[dict]:
    if method == "bm25":
        return engine.search_bm25(query, top_k=pool)
    if method == "semantic":
        return engine.search_semantic(query, top_k=pool)
    if method == "hybrid":
        return engine.search(query, top_k=pool)["results"]
    raise ValueError(method)


def obj_id(item: dict) -> str:
    return f"{item['source']}.{item['table']}"


def top_score(items: list[dict]) -> float | None:
    if not items:
        return None
    for key in ("score", "semantic_score", "bm25_score"):
        if key in items[0]:
            return float(items[0][key])
    return None


def evaluate(engine, queries: list[dict], methods: list[str], k: int, pool: int) -> dict:
    per_query = []
    for q in queries:
        row = {"id": q["id"], "query": q["query"], "category": q["category"],
               "must": q["must"], "acceptable": q["acceptable"], "methods": {}}
        grades = {**{a: 1 for a in q["acceptable"]}, **{m: 2 for m in q["must"]}}
        for method in methods:
            items = run_method(engine, method, q["query"], pool)
            ranked = M.dedupe([obj_id(i) for i in items])
            entry = {"top": ranked[:k], "returned": len(ranked), "top_score": top_score(items)}
            if q["must"]:
                strict = M.drop_neutral(ranked, q["acceptable"])
                entry.update({
                    "precision": M.precision_at_k(strict, q["must"], k),
                    "recall": M.recall_at_k(strict, q["must"], k),
                    "hit": M.hit_at_k(strict, q["must"], k),
                    "rr": M.reciprocal_rank(strict, q["must"]),
                    "ndcg": M.ndcg_at_k(ranked, grades, k),
                    "missed": sorted(set(q["must"]) - set(strict[:k])),
                })
            row["methods"][method] = entry
        per_query.append(row)

    summary = {}
    scored = [r for r in per_query if r["must"]]
    for method in methods:
        summary[method] = {
            "P@K": mean(r["methods"][method]["precision"] for r in scored),
            "R@K": mean(r["methods"][method]["recall"] for r in scored),
            "NDCG@K": mean(r["methods"][method]["ndcg"] for r in scored),
            "MRR": mean(r["methods"][method]["rr"] for r in scored),
            "Hit@K": mean(r["methods"][method]["hit"] for r in scored),
        }
    ceiling = mean(M.max_precision_at_k(r["must"], k) for r in scored)
    return {"k": k, "n_scored": len(scored), "n_total": len(per_query),
            "p_ceiling": ceiling, "summary": summary, "per_query": per_query}


def to_markdown(res: dict, engine_kind: str, queries_sha: str) -> str:
    k, methods = res["k"], list(res["summary"])
    out = [f"# Результаты сравнения поиска (движок `{engine_kind}`, K={k})", "",
           f"Набор: eval/queries.json, sha256 `{queries_sha[:12]}`, запросов: {res['n_total']} "
           f"(в метриках {res['n_scored']}, негативные считаются отдельно).", "",
           f"Потолок Precision@{k} для этого набора: {res['p_ceiling']:.2f} "
           "(у большинства запросов релевантных объектов меньше K).", "",
           "## Сводка", "",
           "| Метод | " + " | ".join(f"P@{k}" if m == "P@K" else m.replace("K", str(k)) for m in next(iter(res["summary"].values()))) + " |",
           "|---|" + "---|" * len(next(iter(res["summary"].values())))]
    for m in methods:
        out.append(f"| {m} | " + " | ".join(f"{v:.3f}" for v in res["summary"][m].values()) + " |")
    out += ["", "## По запросам", "",
            "| ID | Запрос | " + " | ".join(f"R@{k} {m}" for m in methods) + " | Пропущено (последний метод) |",
            "|---|---|" + "---|" * (len(methods) + 1)]
    for r in res["per_query"]:
        if not r["must"]:
            continue
        rec = " | ".join(f"{r['methods'][m]['recall']:.2f}" for m in methods)
        missed = ", ".join(r["methods"][methods[-1]].get("missed", [])) or "—"
        out.append(f"| {r['id']} | {r['query']} | {rec} | {missed} |")
    out += ["", "## Топ-%d по каждому методу" % k, ""]
    for r in res["per_query"]:
        out.append(f"**{r['id']}. {r['query']}** — ожидается: {', '.join(r['must']) or 'ничего (негативный запрос)'}")
        for m in methods:
            e = r["methods"][m]
            mark = ""
            if r["must"]:
                mark = f" (R@{k}={e['recall']:.2f})"
            out.append(f"- {m}{mark}: " + (", ".join(e["top"]) or "пусто"))
        out.append("")
    neg = [r for r in res["per_query"] if not r["must"]]
    if neg:
        out += ["## Негативные запросы", "",
                "| ID | Запрос | " + " | ".join(f"{m}: выдано / лучший score" for m in methods) + " |",
                "|---|---|" + "---|" * len(methods)]
        for r in neg:
            cells = []
            for m in methods:
                e = r["methods"][m]
                s = "—" if e["top_score"] is None else f"{e['top_score']:.3f}"
                cells.append(f"{e['returned']} / {s}")
            out.append(f"| {r['id']} | {r['query']} | " + " | ".join(cells) + " |")
        out.append("")
    return "\n".join(out)


def main() -> int:
    p = argparse.ArgumentParser(description="Оценка качества поиска по каталогу")
    p.add_argument("--catalog", default=str(ROOT / "catalog.json"))
    p.add_argument("--queries", default=str(ROOT / "eval" / "queries.json"))
    p.add_argument("--engine", choices=["search_engine", "hybrid"], default="search_engine")
    p.add_argument("-k", type=int, default=5)
    p.add_argument("--methods", default="bm25,semantic,hybrid",
                   help="через запятую: bm25,semantic,hybrid")
    p.add_argument("--out-dir", default=str(ROOT / "eval"))
    args = p.parse_args()

    methods = [m.strip() for m in args.methods.split(",") if m.strip()]
    for m in methods:
        if m not in METHODS:
            p.error(f"неизвестный метод {m}")

    qpath = Path(args.queries)
    _, queries = load_queries(qpath)
    sha = hashlib.sha256(qpath.read_bytes()).hexdigest()
    engine = build_engine(args.engine, Path(args.catalog), "semantic" in methods or "hybrid" in methods)
    pool = 50
    res = evaluate(engine, queries, methods, args.k, pool)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"results_{args.engine}.json").write_text(
        json.dumps({"queries_sha256": sha, **res}, ensure_ascii=False, indent=2), encoding="utf-8")
    md = to_markdown(res, args.engine, sha)
    (out_dir / f"results_{args.engine}.md").write_text(md, encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
