"""Embedding provider base."""

from __future__ import annotations

from abc import ABC, abstractmethod


class BaseEmbeddingProvider(ABC):
    """Embedding provider 接口."""

    provider_name: str = "base"

    @abstractmethod
    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """批量生成向量."""

    @abstractmethod
    def embed_query(self, text: str) -> list[float]:
        """生成查询向量."""
