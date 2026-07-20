"""Hybrid retrieval service."""

from __future__ import annotations

from collections import defaultdict
from math import log
from time import perf_counter
from typing import Any

from app.rag.embedding.service import EmbeddingService
from app.rag.retrieval.query import normalize_query, rewrite_query, tokenize
from app.rag.vectorstore.service import VectorStore


class Retriever:
    """混合检索器."""

    def __init__(self, embedding_service: EmbeddingService, vector_store: VectorStore):
        self.embedding_service = embedding_service
        self.vector_store = vector_store

    def retrieve(
        self,
        question: str,
        knowledge_base_id: str = "default",
        top_k: int = 8,
    ) -> dict[str, Any]:
        """执行改写、向量检索、稀疏检索与融合."""

        rewrite_started = perf_counter()
        normalized = normalize_query(question)
        rewrites = rewrite_query(normalized)
        rewrite_ms = self._elapsed_ms(rewrite_started)

        dense_results: list[dict[str, Any]] = []
        sparse_results: list[dict[str, Any]] = []

        for rewritten in rewrites:
            dense_results.extend(
                self.vector_store.search(
                    knowledge_base_id=knowledge_base_id,
                    query_vector=self.embedding_service.embed_query(rewritten),
                    top_k=top_k,
                )
            )
            sparse_results.extend(
                self._sparse_search(
                    knowledge_base_id=knowledge_base_id,
                    query=rewritten,
                    top_k=top_k,
                )
            )

        fused = self._rrf_fusion(dense_results, sparse_results, top_k=top_k)
        return {
            "query": normalized,
            "rewrites": rewrites,
            "rewrite_ms": rewrite_ms,
            "dense": dense_results[:top_k],
            "sparse": sparse_results[:top_k],
            "candidates": fused,
        }

    def _sparse_search(
        self,
        knowledge_base_id: str,
        query: str,
        top_k: int,
    ) -> list[dict[str, Any]]:
        """轻量 BM25 风格检索."""

        chunks = self.vector_store.get_chunks(knowledge_base_id)
        if not chunks:
            return []

        query_tokens = tokenize(query)
        docs_tokens = [tokenize(chunk.get("content", "")) for chunk in chunks]
        total_docs = len(docs_tokens)
        doc_freq: defaultdict[str, int] = defaultdict(int)
        for tokens in docs_tokens:
            for token in set(tokens):
                doc_freq[token] += 1

        results: list[dict[str, Any]] = []
        for chunk, tokens in zip(chunks, docs_tokens, strict=True):
            if not tokens:
                continue
            tf_map: defaultdict[str, int] = defaultdict(int)
            for token in tokens:
                tf_map[token] += 1

            score = 0.0
            for token in query_tokens:
                if token not in tf_map:
                    continue
                idf = log((total_docs + 1) / (doc_freq[token] + 1)) + 1
                score += (tf_map[token] / len(tokens)) * idf

            if score <= 0:
                continue

            result = dict(chunk)
            result["score"] = round(score, 6)
            result["source"] = "sparse"
            results.append(result)

        results.sort(key=lambda record: record["score"], reverse=True)
        return results[:top_k]

    @staticmethod
    def _elapsed_ms(started_at: float) -> float:
        """计算阶段耗时."""

        return round((perf_counter() - started_at) * 1000, 2)

    @staticmethod
    def _rrf_fusion(
        dense_results: list[dict[str, Any]],
        sparse_results: list[dict[str, Any]],
        top_k: int,
        k: int = 60,
    ) -> list[dict[str, Any]]:
        """RRF 融合."""

        merged: dict[str, dict[str, Any]] = {}
        for rank, item in enumerate(dense_results, start=1):
            current = merged.setdefault(item["chunk_id"], dict(item))
            current["dense_rank"] = rank
        for rank, item in enumerate(sparse_results, start=1):
            current = merged.setdefault(item["chunk_id"], dict(item))
            current["sparse_rank"] = rank
            current.setdefault("metadata", item.get("metadata", {}))

        fused: list[dict[str, Any]] = []
        for item in merged.values():
            score = 0.0
            if item.get("dense_rank"):
                score += 1.0 / (k + item["dense_rank"])
            if item.get("sparse_rank"):
                score += 1.0 / (k + item["sparse_rank"])
            item["score"] = round(score, 6)
            item["source"] = "hybrid"
            fused.append(item)

        fused.sort(key=lambda record: record["score"], reverse=True)
        return fused[:top_k]
