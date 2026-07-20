"""Planner node for research workflow."""

from __future__ import annotations

import re

from app.agent.state import AgentState

COMPANY_NAMES = ("贵州茅台", "宁德时代", "比亚迪")
SQL_KEYWORDS = ("收入", "营收", "净利润", "利润", "财务", "数据", "数据库", "报表")
RAG_KEYWORDS = ("分析", "原因", "风险", "趋势", "竞争", "格局", "政策", "经营", "行业", "公告", "研报")
ANALYSIS_KEYWORDS = ("分析", "研判", "解读", "比较", "竞争", "行业", "风险", "趋势", "影响")


def _extract_company(question: str) -> str:
    for company in COMPANY_NAMES:
        if company in question:
            return company
    return ""


def _extract_year(question: str) -> str:
    match = re.search(r"(20\d{2})", question)
    return match.group(1) if match else ""


def _append_step(state: AgentState, name: str, detail: str) -> list[dict[str, str]]:
    steps = list(state.get("steps", []))
    steps.append({"name": name, "detail": detail, "status": "completed"})
    return steps


def planner_node(state: AgentState) -> AgentState:
    """解析问题并选择工作流路径."""

    question = state["question"].strip()
    company = _extract_company(question)
    year = _extract_year(question)

    has_sql_signal = bool(company) and any(keyword in question for keyword in SQL_KEYWORDS)
    has_rag_signal = any(keyword in question for keyword in RAG_KEYWORDS)
    is_query_mode = any(question.startswith(prefix) for prefix in ("查询", "查一下", "给我看", "列出"))
    needs_analysis = any(keyword in question for keyword in ANALYSIS_KEYWORDS)

    if has_sql_signal and is_query_mode and not needs_analysis:
        route = "sql_only"
        selected_tools = ["company_query"]
    elif has_sql_signal and has_rag_signal:
        route = "hybrid"
        selected_tools = ["rag_search", "company_query", "financial_analysis"]
    elif has_sql_signal:
        route = "sql_only"
        selected_tools = ["company_query", "financial_analysis"] if needs_analysis else ["company_query"]
    else:
        route = "rag_only"
        selected_tools = ["rag_search", "financial_analysis"] if needs_analysis else ["rag_search"]

    subject = company or "金融研究主题"
    period = f"{year} 年" if year else "当前口径"
    planner_summary = f"识别对象为 {subject}，时间范围为 {period}，执行路径为 {route}。"

    steps = _append_step(
        state,
        "Planner",
        f"完成任务理解，识别研究对象、时间范围和问题类型。{planner_summary}",
    )
    steps = _append_step(
        {**state, "steps": steps},
        "Tool Selection",
        f"选择工具链：{' -> '.join(selected_tools)}。",
    )

    return {
        "question": question,
        "intent": selected_tools[0],
        "route": route,
        "company": company,
        "report_year": year,
        "selected_tools": selected_tools,
        "tool_cursor": 0,
        "planner_summary": planner_summary,
        "steps": steps,
    }
