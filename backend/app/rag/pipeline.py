"""RAG pipeline entry."""

from __future__ import annotations

from datetime import UTC, datetime
from time import perf_counter
from uuid import uuid4

from app.rag.context.service import ContextBuilder
from app.rag.generation.service import LLMService
from app.rag.reranker.service import Reranker
from app.rag.retrieval.service import Retriever


class RAGPipeline:
    """统一 RAG 入口."""

    def __init__(
        self,
        retriever: Retriever,
        reranker: Reranker,
        context_builder: ContextBuilder,
        llm_service: LLMService,
    ):
        self.retriever = retriever
        self.reranker = reranker
        self.context_builder = context_builder
        self.llm_service = llm_service

    def query(self, question: str, knowledge_base_id: str = "default", top_k: int = 8) -> dict:
        """执行完整闭环."""

        total_started = perf_counter()
        retrieval_started = perf_counter()
        retrieval_debug = self.retriever.retrieve(
            question=question,
            knowledge_base_id=knowledge_base_id,
            top_k=top_k,
        )
        retrieval_ms = self._elapsed_ms(retrieval_started)
        rerank_started = perf_counter()
        reranked = self.reranker.rerank(
            question=question,
            chunks=retrieval_debug["candidates"],
            top_k=min(top_k, 5),
        )
        rerank_ms = self._elapsed_ms(rerank_started)
        generation_started = perf_counter()
        context_payload = self.context_builder.build(reranked)
        generation = self.llm_service.generate(
            question=question,
            context=context_payload["context"],
            citations=context_payload["citations"],
        )
        generation_ms = self._elapsed_ms(generation_started)
        total_ms = self._elapsed_ms(total_started)
        citations = [citation.model_dump() for citation in generation["citations"]]
        trace = self._build_trace(
            question=question,
            knowledge_base_id=knowledge_base_id,
            top_k=top_k,
            retrieval_debug=retrieval_debug,
            reranked=reranked,
            context_payload=context_payload,
            answer=generation["answer"],
            citations=citations,
            latency={
                "total_ms": total_ms,
                "rewrite_ms": retrieval_debug.get("rewrite_ms", 0.0),
                "retrieval_ms": retrieval_ms,
                "rerank_ms": rerank_ms,
                "generation_ms": generation_ms,
            },
        )
        return {
            "answer": generation["answer"],
            "citations": citations,
            "retrieval": {
                "query": retrieval_debug["query"],
                "rewrites": retrieval_debug["rewrites"],
                "chunks": reranked,
                "scores": [chunk.get("rerank_score", chunk.get("score", 0.0)) for chunk in reranked],
            },
            "debug": {
                "query": retrieval_debug["query"],
                "dense_results": retrieval_debug["dense"],
                "sparse_results": retrieval_debug["sparse"],
                "fusion_results": retrieval_debug["candidates"],
                "retrieval_candidates": retrieval_debug["candidates"],
                "rerank_results": reranked,
                "context_chunks": context_payload["chunks"],
                "context": context_payload["context"],
                "latency": {
                    "rewrite_ms": retrieval_debug.get("rewrite_ms", 0.0),
                    "retrieval_ms": retrieval_ms,
                    "rerank_ms": rerank_ms,
                    "generation_ms": generation_ms,
                    "total_ms": total_ms,
                },
            },
            "trace": trace,
        }

    @staticmethod
    def _elapsed_ms(started_at: float) -> float:
        return round((perf_counter() - started_at) * 1000, 2)

    def _build_trace(
        self,
        question: str,
        knowledge_base_id: str,
        top_k: int,
        retrieval_debug: dict,
        reranked: list[dict],
        context_payload: dict,
        answer: str,
        citations: list[dict],
        latency: dict[str, float],
    ) -> dict:
        context_text = str(context_payload["context"])
        prompt_tokens = max(1, len(f"{question}\n{context_text}") // 4)
        completion_tokens = max(1, len(answer) // 4)
        return {
            "trace_id": uuid4().hex[:12],
            "query": {
                "original": question,
                "normalized": retrieval_debug["query"],
                "rewrite": retrieval_debug["rewrites"],
            },
            "retrieval_results": {
                "dense": retrieval_debug["dense"],
                "sparse": retrieval_debug["sparse"],
                "fusion": retrieval_debug["candidates"],
            },
            "rerank_results": reranked,
            "context": {
                "text": context_text,
                "chunk_ids": [chunk["chunk_id"] for chunk in context_payload.get("chunks", [])],
            },
            "generation": {
                "answer": answer,
                "citations": citations,
            },
            "latency": latency,
            "token_usage": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
            },
            "runtime": {
                "embedding_provider": self.retriever.embedding_service.provider_name,
                "llm_provider": self.llm_service.provider_name,
                "rerank_provider": "keyword-reranker",
                "top_k": top_k,
                "knowledge_base_id": knowledge_base_id,
            },
            "created_at": datetime.now(UTC).isoformat(),
        }
