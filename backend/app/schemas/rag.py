"""RAG schema."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class DocumentMetadata(BaseModel):
    document_id: str
    title: str = ""
    source: str = ""
    document_type: str = "general"
    company: str = ""
    industry: str = ""
    date: str = ""
    page: int = 0
    chunk_index: int = 0


class DocumentChunk(BaseModel):
    chunk_id: str
    document_id: str
    content: str
    metadata: DocumentMetadata


class SearchChunk(BaseModel):
    chunk_id: str
    document_id: str
    content: str
    score: float
    source: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class Citation(BaseModel):
    index: int
    chunk_id: str
    document_id: str
    title: str
    source: str
    snippet: str


class ChatRequest(BaseModel):
    query: str | None = None
    question: str | None = None
    session_id: str | None = None
    knowledge_base_id: str = "default"
    top_k: int | None = None


class ChatMessagePayload(BaseModel):
    role: str
    content: str
    timestamp: str


class ConversationSummary(BaseModel):
    conversation_id: str
    title: str
    created_at: str
    updated_at: str
    message_count: int


class ConversationDetail(BaseModel):
    conversation_id: str
    title: str
    created_at: str
    updated_at: str
    messages: list[ChatMessagePayload]


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    citations: list[Citation]
    history: list[ChatMessagePayload]
    retrieval_trace: dict[str, Any]
    retrieval: dict[str, Any]
    trace: dict[str, Any]


class DiagnosticsResponse(BaseModel):
    question: str
    normalized_query: str
    query_rewrite: list[str]
    dense_results: list[SearchChunk]
    sparse_results: list[SearchChunk]
    fusion_results: list[SearchChunk]
    retrieval_candidates: list[SearchChunk]
    rerank_results: list[SearchChunk]
    context_chunks: list[SearchChunk] = Field(default_factory=list)
    latency: dict[str, float] = Field(default_factory=dict)
    context: str
    answer: str
    citations: list[Citation]
    trace: dict[str, Any]


# 保留旧名称，兼容现有测试与调用方。
PlaygroundResponse = DiagnosticsResponse
