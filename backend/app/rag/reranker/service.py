"""Reranker service."""

from __future__ import annotations

from app.rag.retrieval.query import tokenize


class Reranker:
    """基于词覆盖和长度惩罚的轻量重排器."""

    def rerank(self, question: str, chunks: list[dict], top_k: int = 5) -> list[dict]:
        """重排检索结果."""

        query_tokens = set(tokenize(question))
        reranked: list[dict] = []
        for chunk in chunks:
            content_tokens = tokenize(chunk.get("content", ""))
            overlap = len(query_tokens.intersection(content_tokens))
            length_bonus = min(len(chunk.get("content", "")) / 300.0, 1.0)
            retrieval_score = float(chunk.get("score", 0.0))
            rerank_score = retrieval_score + overlap * 0.08 + length_bonus * 0.03
            item = dict(chunk)
            item["rerank_score"] = round(rerank_score, 6)
            reranked.append(item)

        reranked.sort(key=lambda item: item["rerank_score"], reverse=True)
        return reranked[:top_k]
