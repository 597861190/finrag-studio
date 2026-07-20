"""API smoke tests."""

from io import BytesIO

from fastapi.testclient import TestClient

from app.main import create_app


def test_dashboard_and_chat_flow():
    client = TestClient(create_app())

    dashboard = client.get("/api/dashboard")
    assert dashboard.status_code == 200
    body = dashboard.json()
    assert body["documents"] >= 3
    assert body["system_health"]["api_status"] == "Online"
    assert "recent_activity" in body

    response = client.post("/api/chat", json={"question": "分析贵州茅台2024年经营情况"})
    assert response.status_code == 200
    assert response.json()["citations"]


def test_upload_and_evaluation_flow():
    client = TestClient(create_app())

    files = {"file": ("sample.txt", BytesIO("测试公司公告：2024年收入增长主要来自新产品放量。".encode("utf-8")), "text/plain")}
    response = client.post("/api/knowledge/upload", data={"knowledge_base_id": "default"}, files=files)
    assert response.status_code == 200
    assert response.json()["status"] == "completed"

    evaluation = client.post(
        "/api/evaluation/run",
        json={
            "question": "2024年收入增长原因是什么",
            "expected_answer": "收入增长来自新产品放量",
            "knowledge_base_id": "default",
        },
    )
    assert evaluation.status_code == 200
    body = evaluation.json()
    assert "retrieval_score" in body
    assert "mrr" in body
    assert "citation_score" in body
    assert "answer_relevance" in body
    assert "retrieval_chunks" in body
    assert "citations" in body


def test_playground_returns_diagnostics_breakdown():
    client = TestClient(create_app())

    response = client.post(
        "/api/playground",
        json={"question": "宁德时代2024年盈利增长原因是什么"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["normalized_query"]
    assert "dense_results" in body
    assert "sparse_results" in body
    assert "fusion_results" in body
    assert body["rerank_results"]
    assert body["context_chunks"]
    assert body["latency"]["total_ms"] >= 0


def test_diagnostics_endpoint_returns_breakdown():
    client = TestClient(create_app())

    response = client.post(
        "/api/diagnostics",
        json={"question": "分析新能源车行业竞争格局"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["normalized_query"]
    assert "dense_results" in body
    assert "sparse_results" in body
    assert "fusion_results" in body
    assert body["context"]
    assert body["context_chunks"]
    assert body["latency"]["retrieval_ms"] >= 0
