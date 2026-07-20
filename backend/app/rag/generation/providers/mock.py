"""Mock LLM provider."""

from __future__ import annotations

from app.rag.generation.providers.base import BaseLLMProvider
from app.schemas.rag import Citation


class MockLLMProvider(BaseLLMProvider):
    """离线可运行的默认生成 provider."""

    provider_name = "mock"

    @staticmethod
    def _citation_value(citation: Citation | dict, key: str, default: str = "") -> str:
        if hasattr(citation, key):
            return str(getattr(citation, key))
        if isinstance(citation, dict):
            value = citation.get(key, default)
            return default if value is None else str(value)
        return default

    def generate(
        self,
        question: str,
        context: str,
        citations: list[Citation],
    ) -> dict[str, object]:
        if not context.strip():
            return {
                "answer": "当前知识库中没有检索到足够相关的金融资料，暂时无法给出可靠回答。",
                "citations": citations,
            }

        answer_lines = [f"基于知识库命中的证据，关于“{question}”可先得到以下结论："]
        for citation in citations[:3]:
            snippet = self._citation_value(citation, "snippet").strip().replace("\n", " ")
            if not snippet:
                continue
            index = self._citation_value(citation, "index", "0")
            title = self._citation_value(citation, "title") or self._citation_value(citation, "source")
            answer_lines.append(f"{index}. {title}：{snippet} [{index}]")

        if len(answer_lines) == 1:
            answer_lines.append("命中文档较少，但当前上下文仍可支持一个保守结论。")

        answer_lines.append("以上回答直接依据检索到的知识库片段生成。")
        return {
            "answer": "\n".join(answer_lines),
            "citations": citations,
        }
