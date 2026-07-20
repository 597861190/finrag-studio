"""Dashboard schema."""

from pydantic import BaseModel


class RetrievalQualitySnapshot(BaseModel):
    recall: float
    mrr: float
    citation_accuracy: float
    faithfulness: float


class SystemHealthSnapshot(BaseModel):
    api_status: str
    pipeline_status: str
    embedding_status: str
    vector_store_status: str
    last_sync: str


class ActivitySummary(BaseModel):
    title: str
    detail: str
    status: str
    timestamp: str


class DashboardStats(BaseModel):
    knowledge_bases: int
    documents: int
    chunks: int
    queries: int
    evaluations: int
    average_evaluation_score: float
    retrieval_quality: RetrievalQualitySnapshot
    system_health: SystemHealthSnapshot
    recent_activity: list[ActivitySummary]
