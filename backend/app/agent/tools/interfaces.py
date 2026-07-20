"""Agent tool interfaces."""

from __future__ import annotations

from typing import Protocol


class RAGSearchBackend(Protocol):
    def query(self, question: str, knowledge_base_id: str = "default", top_k: int = 8) -> dict: ...


class FinancialDatabaseBackend(Protocol):
    def query_company(self, question: str) -> dict: ...


class AnswerGenerationBackend(Protocol):
    def generate(self, question: str, context: str, citations: list) -> dict: ...
