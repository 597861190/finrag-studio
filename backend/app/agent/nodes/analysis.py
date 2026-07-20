"""Financial analysis node."""

from __future__ import annotations

from app.agent.state import AgentState
from app.agent.tools.financial_analysis import financial_analysis_tool


class FinancialAnalysisNode:
    """融合 RAG 和 SQL 证据，输出金融分析摘要。"""

    def __call__(self, state: AgentState) -> AgentState:
        rag_result = state.get("rag_result") or {}
        sql_result = state.get("sql_result") or {}
        rag_context = str(rag_result.get("context", state.get("retrieved_context", ""))).strip()
        sql_context = str(state.get("sql_context", "")).strip()
        question = state["question"]

        result = financial_analysis_tool(question=question, rag_context=rag_context, sql_context=sql_context)

        tool_calls = list(state.get("tool_calls", []))
        tool_calls.append(
            {
                "tool_name": "financial_analysis",
                "tool_input": {
                    "question": question,
                    "has_rag_context": bool(rag_context),
                    "has_sql_context": bool(sql_context),
                },
                "tool_output": result,
            }
        )

        steps = list(state.get("steps", []))
        steps.append(
            {
                "name": "Financial Analysis",
                "detail": "融合知识库证据与结构化财务数据，提炼驱动因素、风险信号与研究建议。",
                "status": "completed",
            }
        )

        analysis_context_lines = [result["summary"], result["recommendation"]]
        if sql_result.get("summary"):
            analysis_context_lines.append(str(sql_result["summary"]))
        return {
            "tool_calls": tool_calls,
            "steps": steps,
            "analysis_result": result,
            "analysis_context": "\n".join(line for line in analysis_context_lines if line),
            "analysis_summary": str(result["summary"]),
            "tool_cursor": int(state.get("tool_cursor", 0)) + 1,
        }
