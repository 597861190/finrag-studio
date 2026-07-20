"""Structured financial query node."""

from __future__ import annotations

from app.agent.state import AgentState
from app.agent.tools.company_query import company_query_tool
from app.sql.database import FinancialDatabase


def _build_sql_citations(result: dict[str, object]) -> list[dict[str, object]]:
    if not result.get("matched"):
        return []

    return [
        {
            "index": 1,
            "chunk_id": "financial-db-row",
            "document_id": "financial-db",
            "title": f"{result.get('company', '公司')} 财务数据库",
            "source": "SQLite financial database",
            "snippet": str(result.get("summary", "")),
        }
    ]


class SQLAgentNode:
    """执行结构化财务查询."""

    def __init__(self, database: FinancialDatabase):
        self.database = database

    def __call__(self, state: AgentState) -> AgentState:
        result = company_query_tool(self.database, state["question"])
        rows = result.get("rows", [])
        context_lines = [str(result.get("summary", ""))]
        for row in rows if isinstance(rows, list) else []:
            context_lines.append(
                f"{row['company']} {row['report_year']} 年收入 {row['revenue']} 亿元，"
                f"净利润 {row['net_profit']} 亿元，增长驱动：{row['revenue_growth_reason']}。"
            )

        tool_calls = list(state.get("tool_calls", []))
        tool_calls.append(
            {
                "tool_name": "company_query",
                "tool_input": {"question": state["question"]},
                "tool_output": result,
            }
        )

        steps = list(state.get("steps", []))
        steps.append(
            {
                "name": "Financial Data Query",
                "detail": (
                    f"读取结构化财务数据库，命中 {len(rows) if isinstance(rows, list) else 0} 条年度记录，"
                    "补充收入、利润与增长原因等定量信息。"
                ),
                "status": "completed",
            }
        )

        return {
            "tool_calls": tool_calls,
            "steps": steps,
            "sql_result": result,
            "sql_context": "\n".join(line for line in context_lines if line),
            "sql_citations": _build_sql_citations(result),
            "tool_cursor": int(state.get("tool_cursor", 0)) + 1,
        }
