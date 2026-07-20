"""Knowledge ingestion tests."""

from __future__ import annotations

from io import BytesIO

from fastapi.testclient import TestClient

from app.main import create_app


def build_simple_pdf(text: str) -> bytes:
    """Build a tiny one-page PDF with extractable ASCII text."""

    escaped = text.replace("\\", "\\\\").replace("(", r"\(").replace(")", r"\)")
    content_stream = f"BT\n/F1 18 Tf\n100 700 Td\n({escaped}) Tj\nET\n"
    content_bytes = content_stream.encode("ascii")

    objects = [
        "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        "2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        (
            "3 0 obj\n"
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            "/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\n"
            "endobj\n"
        ),
        "4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        f"5 0 obj\n<< /Length {len(content_bytes)} >>\nstream\n{content_stream}endstream\nendobj\n",
    ]

    output = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(output))
        output.extend(obj.encode("ascii"))

    xref_offset = len(output)
    output.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    output.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    output.extend(
        (
            "trailer\n"
            f"<< /Size {len(offsets)} /Root 1 0 R >>\n"
            f"startxref\n{xref_offset}\n"
            "%%EOF"
        ).encode("ascii")
    )
    return bytes(output)


def upload_file(client: TestClient, file_name: str, content: bytes, content_type: str):
    return client.post(
        "/api/knowledge/upload",
        data={"knowledge_base_id": "default"},
        files={"file": (file_name, BytesIO(content), content_type)},
    )


def test_upload_txt_md_and_pdf_to_knowledge_base():
    client = TestClient(create_app())

    txt_response = upload_file(
        client,
        "financial_note.txt",
        "收入增长主要来自新产品放量。".encode("utf-8"),
        "text/plain",
    )
    md_response = upload_file(
        client,
        "earnings_update.md",
        "# 业绩更新\n宁德时代储能业务放量，毛利率改善。\n".encode("utf-8"),
        "text/markdown",
    )
    pdf_response = upload_file(
        client,
        "research_brief.pdf",
        build_simple_pdf("FinRAG revenue growth came from new products"),
        "application/pdf",
    )

    assert txt_response.status_code == 200
    assert md_response.status_code == 200
    assert pdf_response.status_code == 200

    txt_body = txt_response.json()
    md_body = md_response.json()
    pdf_body = pdf_response.json()

    assert txt_body["status"] == "completed"
    assert md_body["status"] == "completed"
    assert pdf_body["embedding_status"] == "completed"

    documents = client.get("/api/knowledge/default/documents")
    assert documents.status_code == 200
    docs = documents.json()
    uploaded_doc_ids = {txt_body["document_id"], md_body["document_id"], pdf_body["document_id"]}
    uploaded_docs = [doc for doc in docs if doc["document_id"] in uploaded_doc_ids]
    assert len(uploaded_docs) == 3
    assert all(doc["status"] == "completed" for doc in uploaded_docs)

    txt_chunks = client.get(f"/api/knowledge/default/documents/{txt_body['document_id']}/chunks")
    md_chunks = client.get(f"/api/knowledge/default/documents/{md_body['document_id']}/chunks")
    pdf_chunks = client.get(f"/api/knowledge/default/documents/{pdf_body['document_id']}/chunks")

    assert txt_chunks.status_code == 200
    assert md_chunks.status_code == 200
    assert pdf_chunks.status_code == 200
    assert "新产品放量" in txt_chunks.json()[0]["content"]
    assert "储能业务放量" in md_chunks.json()[0]["content"]
    assert "FinRAG revenue growth" in pdf_chunks.json()[0]["content"]
