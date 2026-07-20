"""SQLite financial database service."""

from __future__ import annotations

import sqlite3
from pathlib import Path


class FinancialDatabase:
    """提供公司财务信息查询."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._bootstrap()

    def _bootstrap(self) -> None:
        """初始化示例财务数据库."""

        connection = sqlite3.connect(self.db_path)
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS company_financials (
                    company TEXT NOT NULL,
                    securities_code TEXT NOT NULL,
                    report_year INTEGER NOT NULL,
                    revenue REAL NOT NULL,
                    net_profit REAL NOT NULL,
                    revenue_growth_reason TEXT NOT NULL,
                    PRIMARY KEY (company, report_year)
                )
                """
            )
            rows = [
                ("贵州茅台", "600519", 2024, 1740.0, 860.0, "直营渠道收入提升、产品结构优化、高端白酒需求稳健"),
                ("宁德时代", "300750", 2024, 4050.0, 520.0, "动力电池出货增长、储能放量、原材料成本回落"),
                ("比亚迪", "002594", 2024, 6450.0, 420.0, "新能源车销量增长、出口提升、规模效应释放"),
            ]
            cursor.executemany(
                """
                INSERT OR REPLACE INTO company_financials
                (company, securities_code, report_year, revenue, net_profit, revenue_growth_reason)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                rows,
            )
            connection.commit()
        finally:
            connection.close()

    def query_company(self, question: str) -> dict[str, object]:
        """根据问题中的公司名查询财务数据."""

        company = self._extract_company(question)
        if not company:
            return {
                "matched": False,
                "company": "",
                "rows": [],
                "summary": "未在问题中识别到明确公司名称。",
            }

        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT company, securities_code, report_year, revenue, net_profit, revenue_growth_reason
                FROM company_financials
                WHERE company = ?
                ORDER BY report_year DESC
                LIMIT 3
                """,
                (company,),
            )
            rows = [dict(row) for row in cursor.fetchall()]
        finally:
            connection.close()

        if not rows:
            return {
                "matched": False,
                "company": company,
                "rows": [],
                "summary": f"数据库中暂无 {company} 的示例财务数据。",
            }

        latest = rows[0]
        summary = (
            f"{latest['company']} {latest['report_year']} 年营业收入约 {latest['revenue']} 亿元，"
            f"净利润约 {latest['net_profit']} 亿元，收入增长原因包括：{latest['revenue_growth_reason']}。"
        )
        return {
            "matched": True,
            "company": company,
            "rows": rows,
            "summary": summary,
        }

    @staticmethod
    def _extract_company(question: str) -> str:
        for company in ("贵州茅台", "宁德时代", "比亚迪"):
            if company in question:
                return company
        return ""
