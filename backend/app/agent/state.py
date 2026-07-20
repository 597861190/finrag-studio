"""Agent state definitions."""

from __future__ import annotations

from typing import Any, Literal, TypedDict


class ToolCall(TypedDict):
    """工具调用记录."""

    tool_name: str
    tool_input: dict[str, Any]
    tool_output: dict[str, Any]


class AgentStep(TypedDict):
    """执行步骤."""

    name: str
    detail: str
    status: str


class AgentState(TypedDict, total=False):
    """Research Agent state."""

    question: str
    intent: Literal["rag_search", "company_query", "financial_analysis"]
    route: Literal["rag_only", "sql_only", "hybrid"]
    tool_calls: list[ToolCall]
    steps: list[AgentStep]
    retrieved_context: str
    citations: list[dict[str, Any]]
    answer: str
    knowledge_base_id: str
    company: str
    report_year: str
    selected_tools: list[str]
    tool_cursor: int
    planner_summary: str
    rag_result: dict[str, Any]
    sql_result: dict[str, Any]
    sql_context: str
    sql_citations: list[dict[str, Any]]
    analysis_result: dict[str, Any]
    analysis_context: str
    analysis_summary: str
