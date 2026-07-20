"""Agent schema."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from app.schemas.rag import Citation


class AgentChatRequest(BaseModel):
    question: str
    knowledge_base_id: str = "default"


class AgentStep(BaseModel):
    name: str
    detail: str
    status: str = "completed"


class ToolCallRecord(BaseModel):
    tool_name: str
    tool_input: dict[str, Any]
    tool_output: dict[str, Any]


class AgentChatResponse(BaseModel):
    answer: str
    route: str = "rag_only"
    planner_summary: str = ""
    analysis_summary: str = ""
    steps: list[AgentStep]
    tool_calls: list[ToolCallRecord]
    citations: list[Citation]
