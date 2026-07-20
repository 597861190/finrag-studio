"""Hash embedding provider."""

from __future__ import annotations

import hashlib

import numpy as np

from app.rag.embedding.providers.base import BaseEmbeddingProvider


class HashEmbeddingProvider(BaseEmbeddingProvider):
    """离线哈希向量 provider."""

    provider_name = "mock"

    def __init__(self, dimension: int = 128):
        self.dimension = dimension

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return [self._embed_text(text).tolist() for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed_text(text).tolist()

    def _embed_text(self, text: str) -> np.ndarray:
        vector = np.zeros(self.dimension, dtype=np.float32)
        normalized = text.strip()
        if not normalized:
            return vector

        grams = [normalized[i : i + 2] for i in range(max(len(normalized) - 1, 1))]
        for gram in grams:
            digest = hashlib.sha256(gram.encode("utf-8")).digest()
            seed = int.from_bytes(digest[:8], byteorder="big", signed=False)
            index = seed % self.dimension
            sign = 1.0 if digest[8] % 2 == 0 else -1.0
            vector[index] += sign

        norm = np.linalg.norm(vector)
        return vector if norm == 0 else vector / norm
