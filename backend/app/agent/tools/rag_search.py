"""RAG search tool."""

from __future__ import annotations

from app.rag.pipeline import RAGPipeline


def rag_search_tool(
    pipeline: RAGPipeline,
    question: str,
    knowledge_base_id: str = "default",
) -> dict[str, object]:
    """调用现有 RAGPipeline."""

    result = pipeline.query(question=question, knowledge_base_id=knowledge_base_id)
    return {
        "answer": result["answer"],
        "citations": result["citations"],
        "context": result["debug"]["context"],
        "retrieval": result["retrieval"],
    }
