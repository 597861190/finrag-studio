"""LLM generation service."""

from __future__ import annotations

from app.config import Settings
from app.rag.generation.providers.base import BaseLLMProvider
from app.rag.generation.providers.mock import MockLLMProvider


class LLMService:
    """默认离线回答生成器."""

    def __init__(self, provider: BaseLLMProvider | None = None):
        self.provider = provider or MockLLMProvider()

    def generate(self, question: str, context: str, citations: list) -> dict[str, object]:
        """根据上下文生成可引用答案."""

        return self.provider.generate(question=question, context=context, citations=citations)

    @property
    def provider_name(self) -> str:
        return self.provider.provider_name

    @classmethod
    def from_settings(cls, settings: Settings) -> "LLMService":
        """根据配置创建 provider."""

        provider_name = settings.llm_provider.lower()
        if provider_name == "mock":
            provider = MockLLMProvider()
        elif provider_name == "deepseek":
            raise NotImplementedError("DeepSeek provider will be added in the next stage.")
        else:
            raise ValueError(f"Unsupported LLM provider: {settings.llm_provider}")
        return cls(provider=provider)
