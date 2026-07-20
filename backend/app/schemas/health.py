"""健康检查 schema."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    app: str
    environment: str
    knowledge_bases: int
    documents: int
    chunks: int
