from __future__ import annotations

import re
from typing import Any

import numpy as np
from rank_bm25 import BM25Plus
from sentence_transformers import SentenceTransformer, util

from src.search_adapter import adapt_sources_to_documents


DOMAIN_SYNONYMS: dict[str, list[str]] = {
    "клиент": ["customer", "customers", "client", "покупатель"],
    "клиенты": ["customer", "customers", "client", "покупатели"],
    "клиентах": ["customer", "customers", "client", "клиент"],
    "клиентов": ["customer", "customers", "client", "клиент"],
    "покупатели": ["customer", "customers", "client", "клиенты"],
    "покупателей": ["customer", "customers", "client", "клиент"],
    "мейлы": ["email", "mail", "почта"],
    "почта": ["email", "mail", "e-mail"],
    "электронная": ["email", "mail", "почта"],
    "телефон": ["phone", "phones", "номер"],
    "телефоны": ["phone", "phones", "номер"],
    "телефонов": ["phone", "phones", "номер"],
    "зарплата": ["salary", "wage", "compensation"],
    "сотрудник": ["employee", "employees", "staff", "hire"],
    "сотрудника": ["employee", "employees", "staff", "hire"],
    "сотрудники": ["employee", "employees", "staff", "hire"],
    "сотрудниках": ["employee", "employees", "staff", "hire"],
    "сотрудников": ["employee", "employees", "staff", "hire"],
    "руководитель": ["reports", "reportsto", "manager", "supervisor"],
    "платеж": ["payment", "payments", "invoice", "total", "amount"],
    "платежи": ["payment", "payments", "invoice", "total", "amount"],
    "платежах": ["payment", "payments", "invoice", "total", "amount"],
    "транзакция": ["transaction", "transactions", "amount", "currency"],
    "транзакции": ["transaction", "transactions", "amount", "currency"],
    "транзакциях": ["transaction", "transactions", "amount", "currency"],
    "операция": ["transaction", "transactions", "status", "created"],
    "операции": ["transaction", "transactions", "status", "created"],
    "статус": ["status", "transaction", "transactions"],
    "создания": ["created", "createdat", "date", "transaction"],
    "песня": ["track", "tracks", "song", "milliseconds", "unitprice"],
    "песни": ["track", "tracks", "song", "milliseconds", "unitprice"],
    "песен": ["track", "tracks", "song", "milliseconds", "unitprice"],
    "длительность": ["milliseconds", "duration", "track"],
    "трек": ["track", "tracks", "playlist"],
    "треки": ["track", "tracks", "playlist"],
    "плейлист": ["playlist", "playlisttrack"],
    "жанр": ["genre", "genres"],
    "жанры": ["genre", "genres"],
    "исполнитель": ["artist", "artists"],
    "исполнители": ["artist", "artists"],
    "альбом": ["album", "albums"],
    "альбомы": ["album", "albums"],
    "купили": ["invoice", "invoiceline", "quantity", "unitprice"],
    "стоит": ["unitprice", "price", "track", "invoiceline"],
    "счет": ["invoice", "billingaddress"],
    "счета": ["invoice", "billingaddress"],
    "счетов": ["invoice", "billingaddress"],
    "адрес": ["address", "billingaddress"],
    "адреса": ["address", "billingaddress"],
}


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


def expand_tokens(tokens: list[str]) -> list[str]:
    expanded = list(tokens)
    for tok in tokens:
        for syn in DOMAIN_SYNONYMS.get(tok, []):
            if syn not in expanded:
                expanded.append(syn)
    return expanded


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
        adapted_docs = adapt_sources_to_documents(sources)
        self.documents = [
            {
                **doc,
                "tokens": normalize_and_tokenize(doc["text"]),
            }
            for doc in adapted_docs
        ]

    def _ensure_embeddings(self) -> None:
        if self._model is None:
            self._model = SentenceTransformer(self.model_name)
        if self._doc_embeddings is None and self.documents:
            texts = [d["text"] for d in self.documents]
            self._doc_embeddings = self._model.encode(texts, convert_to_tensor=True, normalize_embeddings=True)

    def search_bm25(self, query: str, top_k: int = 10) -> list[dict[str, Any]]:
        if not self.documents or self.bm25 is None:
            return []
        q_tokens = expand_tokens(normalize_and_tokenize(query))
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

    def search_semantic(self, query: str, top_k: int = 10, min_score: float = 0.0) -> list[dict[str, Any]]:
        if not self.documents or not query.strip():
            return []
        self._ensure_embeddings()
        q_emb = self._model.encode(query, convert_to_tensor=True, normalize_embeddings=True)
        cos_scores = util.cos_sim(q_emb, self._doc_embeddings)[0].cpu().numpy()
        ranked_idx = np.argsort(cos_scores)[::-1][:top_k]
        out = []
        for idx in ranked_idx:
            sc = float(cos_scores[idx])
            if sc <= 0 or sc < min_score:
                continue
            doc = self.documents[int(idx)]
            out.append({
                "source": doc["source"],
                "table": doc["table"],
                "columns": doc["columns"],
                "score": round(sc, 4),
            })
        return out

    def search(self, query: str, top_k: int = 10, min_semantic_score: float = 0.0) -> dict[str, Any]:
        pool_size = max(top_k * 2, len(self.documents))
        bm25_res = self.search_bm25(query, top_k=pool_size)
        sem_res = self.search_semantic(query, top_k=pool_size, min_score=min_semantic_score)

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