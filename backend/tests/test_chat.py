"""Conversation chat tests."""

from io import BytesIO

from fastapi.testclient import TestClient

from app.main import create_app


def test_chat_creates_session_and_returns_history():
    client = TestClient(create_app())

    response = client.post(
        "/api/chat",
        json={"query": "分析贵州茅台2024年业绩"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["session_id"]
    assert len(body["history"]) == 2
    assert body["retrieval_trace"]["original_query"] == "分析贵州茅台2024年业绩"


def test_chat_supports_follow_up_with_same_session():
    client = TestClient(create_app())

    first = client.post("/api/chat", json={"query": "分析贵州茅台2024年业绩"})
    session_id = first.json()["session_id"]

    second = client.post(
        "/api/chat",
        json={"query": "同比变化原因？", "session_id": session_id},
    )

    assert second.status_code == 200
    body = second.json()
    assert body["session_id"] == session_id
    assert len(body["history"]) == 4
    assert "贵州茅台" in body["retrieval_trace"]["contextual_query"]


def test_chat_session_endpoints_return_history():
    client = TestClient(create_app())

    created = client.post("/api/chat", json={"query": "分析宁德时代2024年盈利增长"})
    session_id = created.json()["session_id"]

    sessions = client.get("/api/chat/sessions")
    detail = client.get(f"/api/chat/sessions/{session_id}")

    assert sessions.status_code == 200
    assert any(item["conversation_id"] == session_id for item in sessions.json())
    assert detail.status_code == 200
    assert detail.json()["conversation_id"] == session_id


def test_chat_uses_uploaded_knowledge_base_content():
    client = TestClient(create_app())

    upload = client.post(
        "/api/knowledge/upload",
        data={"knowledge_base_id": "default"},
        files={
            "file": (
                "uploaded_note.txt",
                BytesIO("本期业绩增长主要来自渠道库存消化完成和新产品放量。".encode("utf-8")),
                "text/plain",
            )
        },
    )

    assert upload.status_code == 200

    response = client.post("/api/chat", json={"query": "本期业绩增长原因是什么"})

    assert response.status_code == 200
    body = response.json()
    assert body["citations"]
    assert "渠道库存消化完成" in body["answer"] or "新产品放量" in body["answer"]
    assert any("渠道库存消化完成" in citation["snippet"] for citation in body["citations"])
