"""Evaluation schema."""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.schemas.rag import Citation, SearchChunk


class EvaluationRequest(BaseModel):
    question: str
    expected_answer: str = ""
    ground_truth: str = ""
    answer: str = ""
    contexts: list[str] = Field(default_factory=list)
    dataset_id: str = ""
    case_id: str = ""
    knowledge_base_id: str = "default"


class EvaluationDatasetCreateRequest(BaseModel):
    dataset_id: str = ""
    name: str
    description: str = ""


class EvaluationCaseCreateRequest(BaseModel):
    case_id: str = ""
    question: str
    answer: str = ""
    contexts: list[str] = Field(default_factory=list)
    ground_truth: str = ""
    category: str = "general"


class EvaluationExperimentRecord(BaseModel):
    experiment_id: str
    dataset_id: str = ""
    case_id: str = ""
    question: str
    answer: str
    ground_truth: str = ""
    contexts: list[str] = Field(default_factory=list)
    retrieval_score: float = 0.0
    mrr: float = 0.0
    citation_score: float = 0.0
    answer_relevance: float = 0.0
    faithfulness: float = 0.0
    answer_relevancy: float = 0.0
    context_precision: float = 0.0
    context_recall: float = 0.0
    ragas_metrics: dict[str, float] = Field(default_factory=dict)
    experiment: dict[str, object] = Field(default_factory=dict)
    trace: dict[str, object] = Field(default_factory=dict)
    retrieval_chunks: list[SearchChunk] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)
    created_at: str = ""


class EvaluationResponse(BaseModel):
    dataset_id: str = ""
    case_id: str = ""
    experiment_id: str = ""
    question: str
    answer: str
    ground_truth: str = ""
    contexts: list[str] = Field(default_factory=list)
    retrieval_score: float
    mrr: float
    citation_score: float
    answer_relevance: float
    faithfulness: float
    answer_relevancy: float
    context_precision: float
    context_recall: float
    ragas_metrics: dict[str, float]
    experiment: dict[str, object]
    trace: dict[str, object]
    retrieval_chunks: list[SearchChunk]
    citations: list[Citation]


class EvaluationCase(BaseModel):
    case_id: str
    question: str
    answer: str = ""
    contexts: list[str] = Field(default_factory=list)
    ground_truth: str
    category: str


class EvaluationDataset(BaseModel):
    dataset_id: str
    name: str
    description: str
    created_at: str = ""
    updated_at: str = ""
    cases: list[EvaluationCase]
