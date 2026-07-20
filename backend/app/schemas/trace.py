"""RAG trace schema."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from app.schemas.rag import Citation


class TraceQuery(BaseModel):
    """Query processing details."""

    original: str
    normalized: str
    rewrite: list[str] = Field(default_factory=list)


class TraceRetrievalResults(BaseModel):
    """Hybrid retrieval results grouped by stage."""

    dense: list[dict[str, Any]] = Field(default_factory=list)
    sparse: list[dict[str, Any]] = Field(default_factory=list)
    fusion: list[dict[str, Any]] = Field(default_factory=list)


class TraceContext(BaseModel):
    """Context sent to the generator."""

    text: str
    chunk_ids: list[str] = Field(default_factory=list)


class TraceGeneration(BaseModel):
    """Generation output and citations."""

    answer: str
    citations: list[Citation] = Field(default_factory=list)


class TraceLatency(BaseModel):
    """Stage latency in milliseconds."""

    total_ms: float = 0.0
    rewrite_ms: float = 0.0
    retrieval_ms: float = 0.0
    rerank_ms: float = 0.0
    generation_ms: float = 0.0


class TraceTokenUsage(BaseModel):
    """Token usage reported or estimated by the runtime."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class TraceRuntime(BaseModel):
    """Runtime configuration for this query."""

    embedding_provider: str
    llm_provider: str
    rerank_provider: str = "default"
    top_k: int
    knowledge_base_id: str


class RAGTrace(BaseModel):
    """Unified RAG trace returned by chat and diagnostics."""

    trace_id: str
    query: TraceQuery
    retrieval_results: TraceRetrievalResults
    rerank_results: list[dict[str, Any]] = Field(default_factory=list)
    context: TraceContext
    generation: TraceGeneration
    latency: TraceLatency
    token_usage: TraceTokenUsage
    runtime: TraceRuntime
    created_at: str
