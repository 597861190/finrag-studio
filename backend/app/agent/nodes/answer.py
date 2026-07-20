"""Answer synthesis node."""

from __future__ import annotations

from app.agent.state import AgentState
from app.rag.generation.service import LLMService


def _renumber_citations(citations: list[dict[str, object]]) -> list[dict[str, object]]:
    normalized: list[dict[str, object]] = []
    for index, citation in enumerate(citations, start=1):
        normalized.append({**citation, "index": index})
    return normalized


class AnswerNode:
    """汇总工具结果并生成最终回答."""

    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def __call__(self, state: AgentState) -> AgentState:
        route = state.get("route", "rag_only")
        rag_result = state.get("rag_result") or {}
        sql_result = state.get("sql_result") or {}
        analysis_result = state.get("analysis_result") or {}
        rag_context = str(rag_result.get("context", "")).strip()
        sql_context = str(state.get("sql_context", "")).strip()
        analysis_context = str(state.get("analysis_context", "")).strip()

        context_sections = []
        if sql_context:
            context_sections.append("Structured Financial Evidence")
            context_sections.append(sql_context)
        if rag_context:
            context_sections.append("Knowledge Base Evidence")
            context_sections.append(rag_context)
        if analysis_context:
            context_sections.append("Financial Analysis Evidence")
            context_sections.append(analysis_context)
        combined_context = "\n".join(section for section in context_sections if section).strip()

        citations = _renumber_citations(
            list(state.get("sql_citations", [])) + list(rag_result.get("citations", []))
        )

        if route == "rag_only" and rag_result.get("answer") and not analysis_context and not sql_context:
            answer = str(rag_result["answer"])
        else:
            generation = self.llm_service.generate(
                question=state["question"],
                context=combined_context,
                citations=citations,
            )
            answer = str(generation["answer"])
            citations = [citation.model_dump() if hasattr(citation, "model_dump") else citation for citation in generation["citations"]]
            citations = _renumber_citations(citations)

        matched = bool(sql_result.get("matched"))
        detail = "基于工具输出完成最终结论生成，并整理引用溯源。"
        if route == "hybrid":
            detail = "融合知识库证据与结构化财务数据，生成带引用的综合研究结论。"
        elif route == "sql_only" and matched:
            detail = "基于结构化财务数据生成结论，并附带数据库引用。"
        if analysis_result:
            detail = "融合检索、结构化数据与金融分析结果，生成带引用的综合研究结论。"

        steps = list(state.get("steps", []))
        steps.append(
            {
                "name": "Answer Generation",
                "detail": detail,
                "status": "completed",
            }
        )

        return {
            "answer": answer,
            "citations": citations,
            "retrieved_context": combined_context or rag_context or sql_context,
            "steps": steps,
            "analysis_context": analysis_context,
        }
