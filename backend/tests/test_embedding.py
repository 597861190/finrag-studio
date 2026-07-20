"""Embedding tests."""

from app.rag.embedding.service import EmbeddingService


def test_embedding_service_returns_expected_shape():
    service = EmbeddingService(dimension=16)
    vectors = service.embed_texts(["贵州茅台", "宁德时代"])

    assert len(vectors) == 2
    assert len(vectors[0]) == 16
    assert vectors[0] != vectors[1]
