"""Dashboard API."""

from fastapi import APIRouter, Request

from app.schemas.dashboard import DashboardStats

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardStats)
def get_dashboard_stats(request: Request) -> DashboardStats:
    """返回首页概览指标."""

    services = request.app.state.services
    metrics = services["metrics_service"]
    total_chunks = services["vector_store"].stats()["chunks"]
    return DashboardStats(
        knowledge_bases=len(services["knowledge_service"].list_knowledge_bases()),
        documents=services["knowledge_service"].total_documents(),
        chunks=total_chunks,
        queries=metrics.query_count,
        evaluations=metrics.evaluation_count,
        average_evaluation_score=metrics.average_evaluation_score,
        retrieval_quality={
            "recall": metrics.quality_snapshot.recall,
            "mrr": metrics.quality_snapshot.mrr,
            "citation_accuracy": metrics.quality_snapshot.citation_accuracy,
            "faithfulness": metrics.quality_snapshot.faithfulness,
        },
        system_health={
            "api_status": "Online",
            "pipeline_status": "Operational",
            "embedding_status": "Completed" if total_chunks else "Ready",
            "vector_store_status": "Active" if total_chunks else "Provisioning",
            "last_sync": metrics.last_sync_at or "Not synced yet",
        },
        recent_activity=[
            {
                "title": event.title,
                "detail": event.detail,
                "status": event.status,
                "timestamp": event.timestamp,
            }
            for event in metrics.recent_activity
        ],
    )
