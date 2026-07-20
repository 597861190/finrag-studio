"""Research conversation 接口."""

from fastapi import APIRouter, HTTPException, Request

from app.schemas.rag import (
    ChatRequest,
    ChatResponse,
    ConversationDetail,
    ConversationSummary,
)

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(request: Request, payload: ChatRequest) -> ChatResponse:
    """执行多轮问答."""

    services = request.app.state.services
    top_k = payload.top_k or services["settings"].retrieval_top_k
    query = (payload.query or payload.question or "").strip()
    if not query:
        raise HTTPException(status_code=400, detail="query is required.")

    result = services["conversation_service"].chat(
        query=query,
        session_id=payload.session_id,
        knowledge_base_id=payload.knowledge_base_id,
        top_k=top_k,
    )
    services["metrics_service"].record_query(
        title="Research session completed",
        detail=f"Resolved a multi-turn query for session {result['session_id']}.",
    )
    return ChatResponse(
        session_id=result["session_id"],
        answer=result["answer"],
        citations=result["citations"],
        history=result["history"],
        retrieval_trace=result["retrieval_trace"],
        retrieval=result["retrieval"],
        trace=result["trace"],
    )


@router.get("/sessions", response_model=list[ConversationSummary])
def list_sessions(request: Request) -> list[ConversationSummary]:
    """列出会话摘要."""

    return request.app.state.services["conversation_service"].list_conversations()


@router.get("/sessions/{session_id}", response_model=ConversationDetail)
def get_session(request: Request, session_id: str) -> ConversationDetail:
    """查看单个会话."""

    conversation = request.app.state.services["conversation_service"].get_conversation(session_id)
    if conversation is None:
        raise HTTPException(status_code=404, detail="conversation not found")
    return ConversationDetail(**conversation)
