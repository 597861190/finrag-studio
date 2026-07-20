"""Agent tests."""

from fastapi.testclient import TestClient

from app.main import create_app


def test_agent_chat_uses_rag_search_for_general_research_question():
    client = TestClient(create_app())

    response = client.post(
        "/api/agent/chat",
        json={"question": "分析新能源车行业竞争格局"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["tool_calls"][0]["tool_name"] == "rag_search"
    assert body["tool_calls"][1]["tool_name"] == "financial_analysis"
    assert body["steps"]
    assert body["citations"]
    assert body["route"] == "rag_only"


def test_agent_chat_uses_company_query_for_financial_question():
    client = TestClient(create_app())

    response = client.post(
        "/api/agent/chat",
        json={"question": "查询宁德时代2024年收入和增长原因"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["tool_calls"][0]["tool_name"] == "company_query"
    assert "宁德时代" in body["answer"]
    assert body["citations"]
    assert body["route"] == "sql_only"


def test_agent_chat_uses_hybrid_route_for_financial_analysis_question():
    client = TestClient(create_app())

    response = client.post(
        "/api/agent/chat",
        json={"question": "分析宁德时代2024年收入增长原因"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["route"] == "hybrid"
    assert [call["tool_name"] for call in body["tool_calls"]] == ["rag_search", "company_query", "financial_analysis"]
    assert any(step["name"] == "Knowledge Retrieval" for step in body["steps"])
    assert any(step["name"] == "Financial Data Query" for step in body["steps"])
    assert any(step["name"] == "Financial Analysis" for step in body["steps"])
    assert body["planner_summary"]


def test_agent_chat_routes_financial_analysis_without_company_to_rag_and_analysis():
    client = TestClient(create_app())

    response = client.post(
        "/api/agent/chat",
        json={"question": "研判新能源汽车行业竞争趋势和风险"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["route"] == "rag_only"
    assert [call["tool_name"] for call in body["tool_calls"]] == ["rag_search", "financial_analysis"]
    assert "analysis_summary" in body
    assert body["analysis_summary"]
