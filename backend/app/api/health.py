"""健康检查接口."""

from fastapi import APIRouter, Request

from app.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    """返回服务状态."""

    services = request.app.state.services
    knowledge_bases = services["knowledge_service"].list_knowledge_bases()
    return HealthResponse(
        status="ok",
        app=request.app.title,
        environment=services["settings"].app_env,
        knowledge_bases=len(knowledge_bases),
        documents=services["knowledge_service"].total_documents(),
        chunks=services["knowledge_service"].total_chunks(),
    )
