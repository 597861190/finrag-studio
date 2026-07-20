"""Agent chat API."""

from fastapi import APIRouter, Request

from app.schemas.agent import AgentChatRequest, AgentChatResponse

router = APIRouter(prefix="/api/agent", tags=["agent"])


@router.post("/chat", response_model=AgentChatResponse)
def agent_chat(request: Request, payload: AgentChatRequest) -> AgentChatResponse:
    """执行 Agent 聊天."""

    services = request.app.state.services
    result = services["research_agent"].invoke(
        question=payload.question,
        knowledge_base_id=payload.knowledge_base_id,
    )
    services["metrics_service"].record_query(
        title="Workflow execution completed",
        detail="Executed a research workflow with tool routing and answer generation.",
    )
    return AgentChatResponse(
        answer=result.get("answer", ""),
        route=result.get("route", "rag_only"),
        planner_summary=result.get("planner_summary", ""),
        analysis_summary=result.get("analysis_summary", ""),
        steps=result.get("steps", []),
        tool_calls=result.get("tool_calls", []),
        citations=result.get("citations", []),
    )
