"""Runtime settings API."""

from fastapi import APIRouter, Request

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("")
def get_runtime_settings(request: Request) -> dict[str, object]:
    """Return platform runtime settings for the configuration page."""

    services = request.app.state.services
    settings = services["settings"]
    return {
        "app_name": settings.app_name,
        "environment": settings.app_env,
        "embedding_provider": services["embedding_service"].provider_name,
        "embedding_dimension": settings.embedding_dimension,
        "llm_provider": services["pipeline"].llm_service.provider_name,
        "llm_model": settings.llm_model,
        "rerank_provider": "keyword-reranker",
        "retrieval_top_k": settings.retrieval_top_k,
        "rerank_top_k": settings.rerank_top_k,
        "context_max_chunks": settings.context_max_chunks,
        "context_max_chars": settings.context_max_chars,
        "sample_kb_enabled": settings.enable_sample_kb,
    }
