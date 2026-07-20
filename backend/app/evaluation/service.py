"""Evaluation service."""

from __future__ import annotations

import json
from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path
from threading import Lock
from typing import Any
from uuid import uuid4

from app.rag.retrieval.query import tokenize
from app.schemas.evaluation import (
    EvaluationCase,
    EvaluationCaseCreateRequest,
    EvaluationDataset,
    EvaluationDatasetCreateRequest,
    EvaluationExperimentRecord,
)
from app.schemas.rag import Citation, SearchChunk

try:  # pragma: no cover - optional dependency
    from datasets import Dataset as RagasDataset  # type: ignore
except Exception:  # pragma: no cover - optional dependency
    RagasDataset = None

try:  # pragma: no cover - optional dependency
    from ragas import evaluate as ragas_evaluate  # type: ignore
except Exception:  # pragma: no cover - optional dependency
    ragas_evaluate = None


class EvaluationService:
    """管理测试集、实验结果与 RAGAS 风格评分。"""

    def __init__(self, store_path: str | Path):
        self.store_path = Path(store_path)
        self._lock = Lock()
        self._state = self._load_state()
        self._ensure_default_datasets()

    @staticmethod
    def _utc_now() -> str:
        return datetime.now(UTC).replace(microsecond=0).isoformat()

    @staticmethod
    def _default_dataset() -> EvaluationDataset:
        return EvaluationDataset(
            dataset_id="financial-rag-core",
            name="Financial RAG Core Benchmark",
            description="面向金融研究问答、增长归因与行业分析的轻量测试集。",
            created_at=EvaluationService._utc_now(),
            updated_at=EvaluationService._utc_now(),
            cases=[
                EvaluationCase(
                    case_id="maotai-2024",
                    question="分析贵州茅台2024年经营情况",
                    answer="贵州茅台2024年直营渠道收入提升，系列酒保持稳定增长，盈利能力继续处于行业领先位置。",
                    contexts=[
                        "贵州茅台2024年继续聚焦高端白酒主业，直营渠道收入提升，系列酒贡献稳定增长。",
                        "公司通过数字化营销和渠道优化增强了终端掌控力，盈利能力保持行业领先。",
                    ],
                    ground_truth="直营渠道收入提升，盈利能力保持行业领先",
                    category="issuer_review",
                ),
                EvaluationCase(
                    case_id="catl-growth",
                    question="宁德时代2024年盈利增长原因是什么",
                    answer="宁德时代2024年盈利增长主要来自动力电池出货增加、储能业务放量和原材料成本回落。",
                    contexts=[
                        "宁德时代管理层表示，2024年盈利增长主要来自动力电池出货规模扩大、储能业务放量、产品结构优化以及原材料成本回落。",
                        "海外客户拓展和技术迭代也带动了毛利率改善。",
                    ],
                    ground_truth="动力电池出货增加、储能业务放量和原材料成本回落",
                    category="growth_attribution",
                ),
                EvaluationCase(
                    case_id="ev-industry",
                    question="分析新能源车行业竞争格局",
                    answer="新能源汽车行业呈现头部集中与差异化竞争并行的格局，整车和电池企业在技术路线与价格带上形成分层。",
                    contexts=[
                        "新能源汽车行业竞争格局呈现头部集中与细分创新并行的特点。",
                        "整车端比亚迪、特斯拉、理想等企业在不同价格带形成差异化竞争，电池与智能驾驶成为关键壁垒。",
                    ],
                    ground_truth="头部集中度提升，整车与电池企业在技术和价格带上形成差异化竞争",
                    category="sector_analysis",
                ),
            ],
        )

    def _load_state(self) -> dict[str, Any]:
        if self.store_path.exists():
            try:
                return json.loads(self.store_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                pass
        return {"datasets": [], "experiments": []}

    def _ensure_default_datasets(self) -> None:
        if self._state.get("datasets"):
            return
        default_dataset = self._default_dataset()
        self._state["datasets"] = [default_dataset.model_dump(mode="json")]
        self._state.setdefault("experiments", [])
        self._save_state()

    def _save_state(self) -> None:
        self.store_path.parent.mkdir(parents=True, exist_ok=True)
        payload = deepcopy(self._state)
        self.store_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    @staticmethod
    def _normalize_contexts(contexts: list[str] | list[dict[str, Any]] | None) -> list[str]:
        if not contexts:
            return []
        normalized: list[str] = []
        for item in contexts:
            if isinstance(item, str):
                text = item.strip()
            elif isinstance(item, dict):
                text = str(item.get("content") or item.get("text") or item.get("snippet") or "").strip()
            else:
                text = str(item).strip()
            if text:
                normalized.append(text)
        return normalized

    @staticmethod
    def _normalize_citations(citations: list[dict[str, Any]] | list[Citation] | None) -> list[Citation]:
        if not citations:
            return []
        return [citation if isinstance(citation, Citation) else Citation.model_validate(citation) for citation in citations]

    @staticmethod
    def _build_search_chunks(chunks: list[dict[str, Any]] | list[SearchChunk] | None) -> list[SearchChunk]:
        if not chunks:
            return []
        return [chunk if isinstance(chunk, SearchChunk) else SearchChunk.model_validate(chunk) for chunk in chunks]

    def list_datasets(self) -> list[EvaluationDataset]:
        return [EvaluationDataset.model_validate(item) for item in self._state.get("datasets", [])]

    def get_dataset(self, dataset_id: str) -> EvaluationDataset | None:
        for item in self._state.get("datasets", []):
            if item.get("dataset_id") == dataset_id:
                return EvaluationDataset.model_validate(item)
        return None

    def create_dataset(self, payload: EvaluationDatasetCreateRequest) -> EvaluationDataset:
        dataset_id = payload.dataset_id or uuid4().hex[:12]
        created_at = self._utc_now()
        dataset = EvaluationDataset(
            dataset_id=dataset_id,
            name=payload.name,
            description=payload.description,
            created_at=created_at,
            updated_at=created_at,
            cases=[],
        )
        with self._lock:
            datasets = [item for item in self._state.get("datasets", []) if item.get("dataset_id") != dataset_id]
            datasets.append(dataset.model_dump(mode="json"))
            self._state["datasets"] = datasets
            self._save_state()
        return dataset

    def add_case(self, dataset_id: str, payload: EvaluationCaseCreateRequest) -> EvaluationDataset:
        dataset = self.get_dataset(dataset_id)
        if dataset is None:
            raise KeyError(f"Dataset not found: {dataset_id}")
        case = EvaluationCase(
            case_id=payload.case_id or uuid4().hex[:12],
            question=payload.question,
            answer=payload.answer,
            contexts=self._normalize_contexts(payload.contexts),
            ground_truth=payload.ground_truth or payload.answer or payload.question,
            category=payload.category,
        )
        updated_cases = [existing for existing in dataset.cases if existing.case_id != case.case_id]
        updated_cases.append(case)
        updated_dataset = EvaluationDataset(
            dataset_id=dataset.dataset_id,
            name=dataset.name,
            description=dataset.description,
            created_at=dataset.created_at,
            updated_at=self._utc_now(),
            cases=updated_cases,
        )
        with self._lock:
            datasets: list[dict[str, Any]] = []
            for item in self._state.get("datasets", []):
                if item.get("dataset_id") == dataset_id:
                    datasets.append(updated_dataset.model_dump(mode="json"))
                else:
                    datasets.append(item)
            self._state["datasets"] = datasets
            self._save_state()
        return updated_dataset

    def list_experiments(self, dataset_id: str | None = None) -> list[EvaluationExperimentRecord]:
        experiments = [EvaluationExperimentRecord.model_validate(item) for item in self._state.get("experiments", [])]
        if dataset_id:
            experiments = [item for item in experiments if item.dataset_id == dataset_id]
        return sorted(experiments, key=lambda item: item.created_at, reverse=True)

    def save_experiment(self, payload: EvaluationExperimentRecord) -> EvaluationExperimentRecord:
        with self._lock:
            experiments = [item for item in self._state.get("experiments", []) if item.get("experiment_id") != payload.experiment_id]
            experiments.append(payload.model_dump(mode="json"))
            self._state["experiments"] = experiments
            self._save_state()
        return payload

    def run(
        self,
        question: str,
        answer: str,
        expected_answer: str = "",
        retrieval_chunks: list[dict[str, Any]] | list[SearchChunk] | None = None,
        citations: list[dict[str, Any]] | list[Citation] | None = None,
        *,
        contexts: list[str] | None = None,
        ground_truth: str = "",
    ) -> dict[str, float]:
        """返回一组兼容旧实现的评分。"""

        return self.score(
            question=question,
            answer=answer,
            expected_answer=expected_answer,
            retrieval_chunks=retrieval_chunks,
            citations=citations,
            contexts=contexts,
            ground_truth=ground_truth,
        )

    def score(
        self,
        question: str,
        answer: str,
        expected_answer: str = "",
        retrieval_chunks: list[dict[str, Any]] | list[SearchChunk] | None = None,
        citations: list[dict[str, Any]] | list[Citation] | None = None,
        *,
        contexts: list[str] | None = None,
        ground_truth: str = "",
    ) -> dict[str, float]:
        """执行 RAGAS 风格评分，必要时回退到本地启发式。"""

        retrieval_chunks = self._build_search_chunks(retrieval_chunks)
        citations = self._normalize_citations(citations)
        contexts = self._normalize_contexts(contexts) or [chunk.content for chunk in retrieval_chunks]
        reference_text = ground_truth or expected_answer or question

        if ragas_evaluate is not None and RagasDataset is not None:
            ragas_scores = self._score_with_ragas(
                question=question,
                answer=answer,
                contexts=contexts,
                reference_text=reference_text,
            )
            if ragas_scores:
                retrieval_score = ragas_scores.get("context_recall", 0.0)
                citation_score = ragas_scores.get("context_precision", 0.0)
                answer_relevance = ragas_scores.get("answer_relevancy", 0.0)
                faithfulness = ragas_scores.get("faithfulness", 0.0)
                mrr = self._estimate_mrr(question, retrieval_chunks)
                return {
                    "retrieval_score": retrieval_score,
                    "mrr": mrr,
                    "citation_score": citation_score,
                    "answer_relevance": answer_relevance,
                    "faithfulness": faithfulness,
                    "answer_relevancy": answer_relevance,
                    "context_precision": citation_score,
                    "context_recall": retrieval_score,
                }

        return self._fallback_score(
            question=question,
            answer=answer,
            expected_answer=expected_answer,
            retrieval_chunks=retrieval_chunks,
            citations=citations,
            contexts=contexts,
            ground_truth=ground_truth,
        )

    def build_experiment_record(
        self,
        *,
        question: str,
        answer: str,
        retrieval_chunks: list[dict[str, Any]] | list[SearchChunk] | None,
        citations: list[dict[str, Any]] | list[Citation] | None,
        trace: dict[str, Any] | None,
        scores: dict[str, float],
        dataset_id: str = "",
        case_id: str = "",
        ground_truth: str = "",
        contexts: list[str] | None = None,
        experiment: dict[str, Any] | None = None,
    ) -> EvaluationExperimentRecord:
        search_chunks = self._build_search_chunks(retrieval_chunks)
        normalized_citations = self._normalize_citations(citations)
        normalized_contexts = self._normalize_contexts(contexts) or [chunk.content for chunk in search_chunks]
        now = self._utc_now()
        record = EvaluationExperimentRecord(
            experiment_id=uuid4().hex[:12],
            dataset_id=dataset_id,
            case_id=case_id,
            question=question,
            answer=answer,
            ground_truth=ground_truth,
            contexts=normalized_contexts,
            retrieval_score=round(scores.get("retrieval_score", 0.0), 4),
            mrr=round(scores.get("mrr", 0.0), 4),
            citation_score=round(scores.get("citation_score", 0.0), 4),
            answer_relevance=round(scores.get("answer_relevance", 0.0), 4),
            faithfulness=round(scores.get("faithfulness", 0.0), 4),
            answer_relevancy=round(scores.get("answer_relevancy", scores.get("answer_relevance", 0.0)), 4),
            context_precision=round(scores.get("context_precision", scores.get("citation_score", 0.0)), 4),
            context_recall=round(scores.get("context_recall", scores.get("retrieval_score", 0.0)), 4),
            ragas_metrics={
                "faithfulness": round(scores.get("faithfulness", 0.0), 4),
                "answer_relevancy": round(scores.get("answer_relevancy", scores.get("answer_relevance", 0.0)), 4),
                "context_precision": round(scores.get("context_precision", scores.get("citation_score", 0.0)), 4),
                "context_recall": round(scores.get("context_recall", scores.get("retrieval_score", 0.0)), 4),
            },
            experiment=experiment or {},
            trace=trace or {},
            retrieval_chunks=search_chunks,
            citations=normalized_citations,
            created_at=now,
        )
        return self.save_experiment(record)

    def _score_with_ragas(
        self,
        *,
        question: str,
        answer: str,
        contexts: list[str],
        reference_text: str,
    ) -> dict[str, float]:
        if RagasDataset is None or ragas_evaluate is None:
            return {}
        try:  # pragma: no cover - optional dependency
            dataset = RagasDataset.from_dict(
                {
                    "question": [question],
                    "answer": [answer],
                    "contexts": [contexts or [""]],
                    "ground_truth": [reference_text],
                }
            )
        except Exception:
            return {}

        metrics: list[Any] = []
        for metric in self._load_ragas_metrics():
            if metric is not None:
                metrics.append(metric)
        if not metrics:
            return {}

        try:  # pragma: no cover - optional dependency
            result = ragas_evaluate(dataset, metrics=metrics)
        except Exception:
            return {}

        scores: dict[str, float] = {}
        try:
            if hasattr(result, "to_pandas"):
                frame = result.to_pandas()
                if not frame.empty:
                    row = frame.iloc[0].to_dict()
                    for key in ("faithfulness", "answer_relevancy", "context_precision", "context_recall"):
                        value = row.get(key)
                        if isinstance(value, (int, float)):
                            scores[key] = float(value)
            elif hasattr(result, "scores"):
                raw_scores = result.scores
                for key in ("faithfulness", "answer_relevancy", "context_precision", "context_recall"):
                    value = raw_scores.get(key)
                    if isinstance(value, (int, float)):
                        scores[key] = float(value)
        except Exception:
            return {}
        return scores

    @staticmethod
    def _load_ragas_metrics() -> list[Any]:
        metric_objects: list[Any] = []
        try:  # pragma: no cover - optional dependency
            from ragas.metrics import answer_relevancy, context_precision, context_recall, faithfulness  # type: ignore

            metric_objects.extend([faithfulness, answer_relevancy, context_precision, context_recall])
            return metric_objects
        except Exception:
            pass

        try:  # pragma: no cover - optional dependency
            from ragas.metrics import AnswerRelevancy, Faithfulness, LLMContextPrecisionWithoutReference, LLMContextRecall  # type: ignore

            metric_objects.extend(
                [
                    Faithfulness(),
                    AnswerRelevancy(),
                    LLMContextPrecisionWithoutReference(),
                    LLMContextRecall(),
                ]
            )
        except Exception:
            return []
        return metric_objects

    def _fallback_score(
        self,
        *,
        question: str,
        answer: str,
        expected_answer: str,
        retrieval_chunks: list[SearchChunk],
        citations: list[Citation],
        contexts: list[str],
        ground_truth: str,
    ) -> dict[str, float]:
        retrieval_score = 0.0
        mrr = 0.0
        if retrieval_chunks:
            query_terms = set(tokenize(question))
            covered = 0
            for index, chunk in enumerate(retrieval_chunks[:3], start=1):
                if query_terms.intersection(tokenize(chunk.content)):
                    covered += 1
                    if mrr == 0.0:
                        mrr = round(1 / index, 4)
            retrieval_score = round(covered / min(len(retrieval_chunks[:3]), 3), 4)

        citation_score = 0.0
        if citations:
            valid = sum(1 for citation in citations if citation.snippet)
            citation_score = round(valid / len(citations), 4)

        answer_terms = set(tokenize(answer))
        reference_text = ground_truth or expected_answer or question
        reference_terms = set(tokenize(reference_text))
        context_terms = set(tokenize(" ".join(contexts)))

        overlap = len(answer_terms.intersection(reference_terms))
        base = max(len(reference_terms), 1)
        answer_relevance = round(min(overlap / base, 1.0), 4)

        answer_support = len(answer_terms.intersection(context_terms))
        faithfulness = round(min(answer_support / max(len(answer_terms), 1), 1.0), 4)

        chunks_with_evidence = 0
        for chunk in retrieval_chunks:
            chunk_terms = set(tokenize(chunk.content))
            if chunk_terms.intersection(reference_terms or answer_terms):
                chunks_with_evidence += 1
        context_precision = round(
            min(chunks_with_evidence / max(len(retrieval_chunks), 1), 1.0),
            4,
        )

        context_recall = round(min(len(context_terms.intersection(reference_terms)) / base, 1.0), 4)

        return {
            "retrieval_score": retrieval_score,
            "mrr": mrr,
            "citation_score": citation_score,
            "answer_relevance": answer_relevance,
            "faithfulness": faithfulness,
            "answer_relevancy": answer_relevance,
            "context_precision": context_precision,
            "context_recall": context_recall,
        }

    @staticmethod
    def _estimate_mrr(question: str, retrieval_chunks: list[SearchChunk]) -> float:
        if not retrieval_chunks:
            return 0.0
        query_terms = set(tokenize(question))
        for index, chunk in enumerate(retrieval_chunks[:10], start=1):
            if query_terms.intersection(tokenize(chunk.content)):
                return round(1 / index, 4)
        return 0.0
