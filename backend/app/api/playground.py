"""检索诊断接口."""

from fastapi import APIRouter, Request

from app.schemas.rag import ChatRequest, DiagnosticsResponse

router = APIRouter(prefix="/api/playground", tags=["playground"])


def _build_diagnostics_response(request: Request, payload: ChatRequest) -> DiagnosticsResponse:
    """返回完整调试信息."""

    services = request.app.state.services
    top_k = payload.top_k or services["settings"].retrieval_top_k
    result = services["pipeline"].query(
        question=payload.question,
        knowledge_base_id=payload.knowledge_base_id,
        top_k=top_k,
    )
    services["metrics_service"].record_query(
        title="Diagnostics run completed",
        detail="Executed retrieval diagnostics for a research query.",
    )
    return DiagnosticsResponse(
        question=payload.question,
        normalized_query=result["debug"]["query"],
        query_rewrite=result["retrieval"]["rewrites"],
        dense_results=result["debug"]["dense_results"],
        sparse_results=result["debug"]["sparse_results"],
        fusion_results=result["debug"]["fusion_results"],
        retrieval_candidates=result["debug"]["retrieval_candidates"],
        rerank_results=result["debug"]["rerank_results"],
        context_chunks=result["debug"]["context_chunks"],
        latency=result["debug"]["latency"],
        context=result["debug"]["context"],
        answer=result["answer"],
        citations=result["citations"],
        trace=result["trace"],
    )


@router.post("", response_model=DiagnosticsResponse)
def playground(request: Request, payload: ChatRequest) -> DiagnosticsResponse:
    """兼容旧版检索调试入口."""

    return _build_diagnostics_response(request, payload)


diagnostics_router = APIRouter(prefix="/api/diagnostics", tags=["diagnostics"])


@diagnostics_router.post("", response_model=DiagnosticsResponse)
def diagnostics(request: Request, payload: ChatRequest) -> DiagnosticsResponse:
    """返回完整检索诊断信息."""

    return _build_diagnostics_response(request, payload)
