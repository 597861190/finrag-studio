"""知识库 schema."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class KnowledgeBaseSummary(BaseModel):
    knowledge_base_id: str
    name: str
    document_count: int
    chunk_count: int
    embedding_status: str = "completed"


class KnowledgeDocumentInput(BaseModel):
    title: str
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class KnowledgeIngestRequest(BaseModel):
    knowledge_base_id: str = "default"
    documents: list[KnowledgeDocumentInput]


class KnowledgeIngestResponse(BaseModel):
    knowledge_base_id: str
    document_count: int
    chunk_count: int


class KnowledgeUploadResponse(BaseModel):
    knowledge_base_id: str
    file_name: str
    document_count: int
    chunk_count: int
    status: str
    document_id: str = ""
    embedding_status: str = "completed"


class KnowledgeDocumentSummary(BaseModel):
    document_id: str
    knowledge_base_id: str
    title: str
    source: str
    document_type: str
    chunk_count: int
    page_count: int = 0
    embedding_status: str = "completed"
    status: str = "completed"
    indexed_at: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)


class KnowledgeChunkSummary(BaseModel):
    chunk_id: str
    document_id: str
    knowledge_base_id: str
    page: int = 0
    chunk_index: int = 0
    content: str
    token_count: int
    embedding_status: str = "completed"
    metadata: dict[str, Any] = Field(default_factory=dict)
