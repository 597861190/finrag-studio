"""Evaluation API."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from app.schemas.evaluation import (
    EvaluationCaseCreateRequest,
    EvaluationDataset,
    EvaluationDatasetCreateRequest,
    EvaluationExperimentRecord,
    EvaluationRequest,
    EvaluationResponse,
)

router = APIRouter(prefix="/api/evaluation", tags=["evaluation"])


def _get_evaluation_service(request: Request):
    services = request.app.state.services
    return services["evaluation_service"], services


@router.get("/datasets", response_model=list[EvaluationDataset])
def list_evaluation_datasets(request: Request) -> list[EvaluationDataset]:
    """返回测试集列表."""

    evaluation_service, _ = _get_evaluation_service(request)
    return evaluation_service.list_datasets()


@router.post("/datasets", response_model=EvaluationDataset)
def create_evaluation_dataset(request: Request, payload: EvaluationDatasetCreateRequest) -> EvaluationDataset:
    """创建测试集."""

    evaluation_service, _ = _get_evaluation_service(request)
    return evaluation_service.create_dataset(payload)


@router.get("/datasets/{dataset_id}", response_model=EvaluationDataset)
def get_evaluation_dataset(request: Request, dataset_id: str) -> EvaluationDataset:
    """返回单个测试集."""

    evaluation_service, _ = _get_evaluation_service(request)
    dataset = evaluation_service.get_dataset(dataset_id)
    if dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return dataset


@router.post("/datasets/{dataset_id}/cases", response_model=EvaluationDataset)
def add_evaluation_case(
    request: Request,
    dataset_id: str,
    payload: EvaluationCaseCreateRequest,
) -> EvaluationDataset:
    """向测试集追加样本."""

    evaluation_service, _ = _get_evaluation_service(request)
    try:
        return evaluation_service.add_case(dataset_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Dataset not found") from exc


@router.get("/experiments", response_model=list[EvaluationExperimentRecord])
def list_evaluation_experiments(request: Request, dataset_id: str | None = None) -> list[EvaluationExperimentRecord]:
    """返回历史实验."""

    evaluation_service, _ = _get_evaluation_service(request)
    return evaluation_service.list_experiments(dataset_id=dataset_id)


@router.post("/run", response_model=EvaluationResponse)
def run_evaluation(request: Request, payload: EvaluationRequest) -> EvaluationResponse:
    """执行单轮 RAG 评估."""

    evaluation_service, services = _get_evaluation_service(request)
    pipeline = services["pipeline"]
    metrics_service = services["metrics_service"]
    settings = services["settings"]

    dataset = evaluation_service.get_dataset(payload.dataset_id) if payload.dataset_id else None
    case = None
    if dataset and payload.case_id:
        case = next((item for item in dataset.cases if item.case_id == payload.case_id), None)
        if case is None:
            raise HTTPException(status_code=404, detail="Case not found")

    question = payload.question or (case.question if case else "")
    if not question:
        raise HTTPException(status_code=400, detail="Question is required")

    expected_answer = (
        payload.expected_answer
        or payload.ground_truth
        or (case.ground_truth if case else "")
        or (case.answer if case else "")
    )
    ground_truth = payload.ground_truth or expected_answer or (case.ground_truth if case else "")
    case_contexts = payload.contexts or (case.contexts if case else [])

    result = pipeline.query(
        question=question,
        knowledge_base_id=payload.knowledge_base_id,
        top_k=settings.retrieval_top_k,
    )
    answer = result["answer"]
    retrieval_chunks = result["retrieval"]["chunks"]
    citations = result["citations"]
    trace = result["trace"]
    contexts = case_contexts or [chunk.get("content", "") for chunk in retrieval_chunks]

    scores = evaluation_service.run(
        question=question,
        answer=answer,
        expected_answer=expected_answer,
        retrieval_chunks=retrieval_chunks,
        citations=citations,
        contexts=contexts,
        ground_truth=ground_truth,
    )

    record = evaluation_service.build_experiment_record(
        question=question,
        answer=answer,
        retrieval_chunks=retrieval_chunks,
        citations=citations,
        trace=trace,
        scores=scores,
        dataset_id=dataset.dataset_id if dataset else payload.dataset_id,
        case_id=case.case_id if case else payload.case_id,
        ground_truth=ground_truth,
        contexts=contexts,
        experiment={
            "dataset_id": dataset.dataset_id if dataset else payload.dataset_id,
            "case_id": case.case_id if case else payload.case_id,
            "knowledge_base_id": payload.knowledge_base_id,
            "chunk_size": 320,
            "chunk_overlap": 40,
            "embedding_model": services["embedding_service"].provider_name,
            "retrieval_strategy": "hybrid",
            "top_k": settings.retrieval_top_k,
            "rerank": True,
        },
    )
    metrics_service.record_evaluation(
        (scores["retrieval_score"] + scores["citation_score"] + scores["faithfulness"]) / 3,
        retrieval_score=scores["retrieval_score"],
        citation_score=scores["citation_score"],
        faithfulness=scores["faithfulness"],
        mrr=scores["mrr"],
    )

    return EvaluationResponse(
        dataset_id=record.dataset_id,
        case_id=record.case_id,
        experiment_id=record.experiment_id,
        question=question,
        answer=answer,
        ground_truth=ground_truth,
        contexts=contexts,
        retrieval_score=scores["retrieval_score"],
        mrr=scores["mrr"],
        citation_score=scores["citation_score"],
        answer_relevance=scores["answer_relevance"],
        faithfulness=scores["faithfulness"],
        answer_relevancy=scores["answer_relevancy"],
        context_precision=scores["context_precision"],
        context_recall=scores["context_recall"],
        ragas_metrics=record.ragas_metrics,
        experiment={**record.experiment, "experiment_id": record.experiment_id, "created_at": record.created_at},
        trace=trace,
        retrieval_chunks=retrieval_chunks,
        citations=citations,
    )
