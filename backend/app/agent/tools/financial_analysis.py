"""Financial analysis tool."""

from __future__ import annotations

from collections import Counter


POSITIVE_HINTS = ("增长", "提升", "改善", "放量", "回落", "优化", "稳健", "领先", "扩张")
RISK_HINTS = ("风险", "压力", "波动", "下行", "收缩", "竞争", "不确定", "挑战")


def financial_analysis_tool(question: str, rag_context: str, sql_context: str) -> dict[str, object]:
    """基于工具上下文生成轻量金融分析结论。"""

    combined_text = "\n".join(part for part in (rag_context, sql_context) if part).strip()
    tokens = Counter(token for token in combined_text.replace("\n", " ").split() if token)
    positive_hits = sum(1 for hint in POSITIVE_HINTS if hint in combined_text)
    risk_hits = sum(1 for hint in RISK_HINTS if hint in combined_text)
    dominant_terms = [term for term, _ in tokens.most_common(4)]

    if not combined_text:
        summary = "当前没有足够的知识库或结构化数据支持深入分析，建议补充更多证据后再判断。"
    else:
        summary = (
            f"围绕“{question}”的证据显示，正向驱动词命中 {positive_hits} 项，"
            f"风险信号命中 {risk_hits} 项，核心主题集中在：{'、'.join(dominant_terms) or '暂无明显关键词'}。"
        )

    recommendation = "结论应保持审慎，继续观察后续披露与经营数据。"
    if positive_hits > risk_hits:
        recommendation = "整体偏向正面，可优先关注增长持续性、利润率改善和渠道/产品结构优化。"
    elif risk_hits > positive_hits:
        recommendation = "风险信号偏多，建议重点跟踪竞争、成本与需求波动。"

    return {
        "summary": summary,
        "recommendation": recommendation,
        "signals": {
            "positive": positive_hits,
            "risk": risk_hits,
        },
        "key_terms": dominant_terms,
    }
