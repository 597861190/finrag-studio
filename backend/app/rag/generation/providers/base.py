"""LLM provider base."""

from __future__ import annotations

from abc import ABC, abstractmethod

from app.schemas.rag import Citation


class BaseLLMProvider(ABC):
    """LLM provider 接口."""

    provider_name: str = "base"

    @abstractmethod
    def generate(self, question: str, context: str, citations: list[Citation]) -> dict[str, object]:
        """生成回答."""
