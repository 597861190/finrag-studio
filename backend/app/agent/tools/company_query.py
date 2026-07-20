"""Company query tool."""

from __future__ import annotations

from app.sql.database import FinancialDatabase


def company_query_tool(database: FinancialDatabase, question: str) -> dict[str, object]:
    """查询金融示例数据库."""

    return database.query_company(question)
