"""内存向量存储."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

import numpy as np


class VectorStore:
    """最小可运行的向量存储实现."""

    def __init__(self):
        self._collections: dict[str, list[dict[str, Any]]] = defaultdict(list)

    def add_documents(
        self,
        knowledge_base_id: str,
        chunks: list[dict[str, Any]],
        vectors: list[list[float]],
    ) -> int:
        """写入切片及向量."""

        for chunk, vector in zip(chunks, vectors, strict=True):
            self._collections[knowledge_base_id].append(
                {
                    "chunk": chunk,
                    "vector": self._normalize(vector),
                }
            )
        return len(chunks)

    def search(
        self,
        knowledge_base_id: str,
        query_vector: list[float],
        top_k: int = 8,
    ) -> list[dict[str, Any]]:
        """向量相似度检索."""

        items = self._collections.get(knowledge_base_id, [])
        if not items:
            return []

        query = self._normalize(query_vector)
        results: list[dict[str, Any]] = []
        for item in items:
            score = float(np.dot(item["vector"], query))
            result = dict(item["chunk"])
            result["score"] = round(score, 6)
            result["source"] = "dense"
            results.append(result)

        results.sort(key=lambda record: record["score"], reverse=True)
        return results[:top_k]

    def get_chunks(self, knowledge_base_id: str) -> list[dict[str, Any]]:
        """返回指定知识库的全部切片."""

        return [dict(item["chunk"]) for item in self._collections.get(knowledge_base_id, [])]

    def stats(self, knowledge_base_id: str | None = None) -> dict[str, int]:
        """统计信息."""

        if knowledge_base_id is not None:
            return {"chunks": len(self._collections.get(knowledge_base_id, []))}
        return {
            "knowledge_bases": len(self._collections),
            "chunks": sum(len(items) for items in self._collections.values()),
        }

    @staticmethod
    def _normalize(vector: list[float]) -> np.ndarray:
        array = np.asarray(vector, dtype=np.float32)
        norm = np.linalg.norm(array)
        return array if norm == 0 else array / norm
