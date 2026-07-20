"""Embedding service."""

from __future__ import annotations

from app.config import Settings
from app.rag.embedding.providers.base import BaseEmbeddingProvider
from app.rag.embedding.providers.hash import HashEmbeddingProvider


class EmbeddingService:
    """统一 Embedding 接口.

    默认使用可离线运行的哈希向量，后续可替换为 BGE 等真实模型。
    """

    def __init__(self, provider: BaseEmbeddingProvider | None = None, dimension: int = 128):
        self.provider = provider or HashEmbeddingProvider(dimension=dimension)

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """将文本列表转成向量."""

        return self.provider.embed_texts(texts)

    def embed_query(self, text: str) -> list[float]:
        """查询向量."""

        return self.provider.embed_query(text)

    @property
    def provider_name(self) -> str:
        return self.provider.provider_name

    @classmethod
    def from_settings(cls, settings: Settings) -> "EmbeddingService":
        """根据配置创建 provider."""

        provider_name = settings.embedding_provider.lower()
        if provider_name in {"mock", "hash"}:
            provider = HashEmbeddingProvider(dimension=settings.embedding_dimension)
        elif provider_name == "bge":
            raise NotImplementedError("BGE provider will be added in the next stage.")
        else:
            raise ValueError(f"Unsupported embedding provider: {settings.embedding_provider}")
        return cls(provider=provider)
