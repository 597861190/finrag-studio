"""Vector store tests."""

from app.rag.embedding.service import EmbeddingService
from app.rag.vectorstore.service import VectorStore


def test_vector_store_add_and_search():
    embedding = EmbeddingService(dimension=16)
    store = VectorStore()
    chunks = [
        {
            "chunk_id": "c1",
            "document_id": "d1",
            "content": "贵州茅台直营渠道收入提升",
            "metadata": {"title": "茅台年报", "source": "annual_report"},
        },
        {
            "chunk_id": "c2",
            "document_id": "d2",
            "content": "宁德时代储能业务放量",
            "metadata": {"title": "宁德时代纪要", "source": "announcement"},
        },
    ]
    vectors = embedding.embed_texts([item["content"] for item in chunks])
    store.add_documents("default", chunks, vectors)

    results = store.search("default", embedding.embed_query("贵州茅台收入"), top_k=1)

    assert len(results) == 1
    assert results[0]["chunk_id"] == "c1"
