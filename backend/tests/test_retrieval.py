"""Retrieval tests."""

from app.rag.embedding.service import EmbeddingService
from app.rag.retrieval.service import Retriever
from app.rag.vectorstore.service import VectorStore


def test_retriever_returns_relevant_candidates():
    embedding = EmbeddingService(dimension=32)
    store = VectorStore()
    chunks = [
        {
            "chunk_id": "c1",
            "document_id": "d1",
            "content": "贵州茅台2024年直营渠道收入提升，盈利能力保持领先。",
            "metadata": {"title": "贵州茅台年报", "source": "annual_report"},
        },
        {
            "chunk_id": "c2",
            "document_id": "d2",
            "content": "新能源汽车行业政策推动充电基础设施建设。",
            "metadata": {"title": "行业研报", "source": "report"},
        },
    ]
    store.add_documents("default", chunks, embedding.embed_texts([item["content"] for item in chunks]))
    retriever = Retriever(embedding_service=embedding, vector_store=store)

    result = retriever.retrieve("分析贵州茅台2024年经营情况", top_k=2)

    assert result["candidates"]
    assert result["candidates"][0]["chunk_id"] == "c1"
