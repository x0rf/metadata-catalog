from __future__ import annotations

import re
from typing import Any
import numpy as np
from rank_bm25 import BM25Plus
from sentence_transformers import SentenceTransformer, util


def normalize_and_tokenize(text: str) -> list[str]:
    if not text:
        return []
    raw_words = re.findall(r"[a-zа-яё0-9]+", str(text).lower())
    spaced = re.sub(r"([a-zа-яё])([A-ZА-ЯЁ])", r"\1 \2", str(text))
    spaced = spaced.replace("_", " ").replace("-", " ").replace(".", " ")
    split_words = re.findall(r"[a-zа-яё0-9]+", spaced.lower())
    tokens = list(split_words)
    for w in raw_words:
        if w not in tokens:
            tokens.append(w)
    return tokens


class HybridSearchEngine:
    MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

    def __init__(self, sources: list[dict[str, Any]], rrf_k: int = 60, model_name: str | None = None):
        self.rrf_k = rrf_k
        self.model_name = model_name or self.MODEL_NAME
        self.documents: list[dict[str, Any]] = []
        self._build_corpus(sources)

        tokenized = [doc["tokens"] for doc in self.documents]
        # BM25Plus гарантирует положительный IDF даже на маленьких каталогах из 1-2 таблиц
        self.bm25 = BM25Plus(tokenized) if tokenized else None
        self._model: SentenceTransformer | None = None
        self._doc_embeddings = None

    def _build_corpus(self, sources: list[dict[str, Any]]) -> None:
        for src in sources:
            src_id = str(src.get("id", ""))
            src_type = str(src.get("type", ""))
            for tbl in src.get("tables", []):
                t_name = str(tbl.get("name", ""))
                cols = tbl.get("columns", [])
                col_names = [str(c.get("name", "")) for c in cols if c.get("name")]

                parts = [f"source {src_id} {src_type}", f"table {t_name}"]
                for c in cols:
                    c_name = str(c.get("name", ""))
                    c_type = str(c.get("type", ""))
                    pii = c.get("pii_type")
                    samples = [str(s) for s in c.get("samples", [])[:3] if s is not None]
                    col_desc = f"column {c_name} {c_type}"
                    if pii:
                        col_desc += f" pii {pii}"
                    if samples:
                        col_desc += " examples " + " ".join(samples)
                    parts.append(col_desc)

                raw_text = " | ".join(parts)
                self.documents.append({
                    "source": src_id,
                    "table": t_name,
                    "columns": col_names,
                    "text": raw_text,
                    "tokens": normalize_and_tokenize(raw_text),
                })

    def _ensure_embeddings(self) -> None:
        if self._model is None:
            self._model = SentenceTransformer(self.model_name)
        if self._doc_embeddings is None and self.documents:
            texts = [d["text"] for d in self.documents]
            self._doc_embeddings = self._model.encode(texts, convert_to_tensor=True, normalize_embeddings=True)

    def search_bm25(self, query: str, top_k: int = 10) -> list[dict[str, Any]]:
        if not self.documents or self.bm25 is None:
            return []
        q_tokens = normalize_and_tokenize(query)
        if not q_tokens:
            return []
        scores = self.bm25.get_scores(q_tokens)
        ranked_idx = np.argsort(scores)[::-1]
        out = []
        for idx in ranked_idx:
            sc = float(scores[idx])
            if sc <= 0:
                continue
            doc = self.documents[int(idx)]
            out.append({
                "source": doc["source"],
                "table": doc["table"],
                "columns": doc["columns"],
                "score": round(sc, 4),
            })
            if len(out) >= top_k:
                break
        return out

    def search_semantic(self, query: str, top_k: int = 10) -> list[dict[str, Any]]:
        if not self.documents or not query.strip():
            return []
        self._ensure_embeddings()
        q_emb = self._model.encode(query, convert_to_tensor=True, normalize_embeddings=True)
        cos_scores = util.cos_sim(q_emb, self._doc_embeddings)[0].cpu().numpy()
        ranked_idx = np.argsort(cos_scores)[::-1][:top_k]
        out = []
        for idx in ranked_idx:
            sc = float(cos_scores[idx])
            if sc <= 0:
                continue
            doc = self.documents[int(idx)]
            out.append({
                "source": doc["source"],
                "table": doc["table"],
                "columns": doc["columns"],
                "score": round(sc, 4),
            })
        return out

    def search(self, query: str, top_k: int = 10) -> dict[str, Any]:
        pool_size = max(top_k * 2, len(self.documents))
        bm25_res = self.search_bm25(query, top_k=pool_size)
        sem_res = self.search_semantic(query, top_k=pool_size)

        fused: dict[tuple[str, str], dict[str, Any]] = {}

        for rank, item in enumerate(bm25_res, start=1):
            key = (item["source"], item["table"])
            entry = fused.setdefault(key, {
                "source": item["source"],
                "table": item["table"],
                "columns": item["columns"],
                "score": 0.0,
                "matched_by": [],
            })
            entry["score"] += 1.0 / (self.rrf_k + rank)
            entry["matched_by"].append("bm25")

        for rank, item in enumerate(sem_res, start=1):
            key = (item["source"], item["table"])
            entry = fused.setdefault(key, {
                "source": item["source"],
                "table": item["table"],
                "columns": item["columns"],
                "score": 0.0,
                "matched_by": [],
            })
            entry["score"] += 1.0 / (self.rrf_k + rank)
            entry["matched_by"].append("semantic")

        sorted_items = sorted(fused.values(), key=lambda x: x["score"], reverse=True)[:top_k]
        for item in sorted_items:
            item["score"] = round(item["score"], 4)

        return {"query": query, "results": sorted_items}
