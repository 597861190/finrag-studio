"""Pipeline tests."""

from app.ingestion.chunker import DocumentChunker
from app.ingestion.parser import DocumentParser
from app.knowledge.service import KnowledgeService
from app.rag.context.service import ContextBuilder
from app.rag.embedding.service import EmbeddingService
from app.rag.generation.service import LLMService
from app.rag.pipeline import RAGPipeline
from app.rag.reranker.service import Reranker
from app.rag.retrieval.service import Retriever
from app.rag.vectorstore.service import VectorStore


def test_rag_pipeline_returns_answer_and_citations():
    embedding = EmbeddingService(dimension=32)
    vector_store = VectorStore()
    knowledge_service = KnowledgeService(
        parser=DocumentParser(),
        chunker=DocumentChunker(chunk_size=120, overlap=20),
        embedding_service=embedding,
        vector_store=vector_store,
    )
    knowledge_service.bootstrap_sample_knowledge_base()

    pipeline = RAGPipeline(
        retriever=Retriever(embedding_service=embedding, vector_store=vector_store),
        reranker=Reranker(),
        context_builder=ContextBuilder(max_chunks=3, max_chars=1200),
        llm_service=LLMService(),
    )

    result = pipeline.query("宁德时代2024年盈利增长原因是什么")

    assert "宁德时代" in result["answer"]
    assert result["citations"]
    assert result["retrieval"]["chunks"]
    assert result["debug"]["dense_results"]
    assert result["debug"]["sparse_results"]
    assert result["debug"]["fusion_results"]
