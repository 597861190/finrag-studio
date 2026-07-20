"""知识库接口."""

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile

from app.schemas.knowledge import (
    KnowledgeIngestRequest,
    KnowledgeIngestResponse,
    KnowledgeBaseSummary,
    KnowledgeChunkSummary,
    KnowledgeDocumentSummary,
    KnowledgeUploadResponse,
)

router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])


@router.get("", response_model=list[KnowledgeBaseSummary])
def list_knowledge_bases(request: Request) -> list[KnowledgeBaseSummary]:
    """列出知识库."""

    return request.app.state.services["knowledge_service"].list_knowledge_bases()


@router.get("/{knowledge_base_id}/documents", response_model=list[KnowledgeDocumentSummary])
def list_documents(request: Request, knowledge_base_id: str) -> list[KnowledgeDocumentSummary]:
    """列出知识库文档."""

    return request.app.state.services["knowledge_service"].list_documents(knowledge_base_id)


@router.get("/{knowledge_base_id}/chunks", response_model=list[KnowledgeChunkSummary])
def list_chunks(request: Request, knowledge_base_id: str) -> list[KnowledgeChunkSummary]:
    """列出知识库切片."""

    return request.app.state.services["knowledge_service"].list_chunks(knowledge_base_id)


@router.get("/{knowledge_base_id}/documents/{document_id}/chunks", response_model=list[KnowledgeChunkSummary])
def list_document_chunks(
    request: Request,
    knowledge_base_id: str,
    document_id: str,
) -> list[KnowledgeChunkSummary]:
    """列出指定文档切片."""

    return request.app.state.services["knowledge_service"].list_chunks(
        knowledge_base_id=knowledge_base_id,
        document_id=document_id,
    )


@router.post("/ingest", response_model=KnowledgeIngestResponse)
def ingest_knowledge(request: Request, payload: KnowledgeIngestRequest) -> KnowledgeIngestResponse:
    """导入文本知识."""

    services = request.app.state.services
    result = services["knowledge_service"].ingest_documents(
        knowledge_base_id=payload.knowledge_base_id,
        documents=[document.model_dump() for document in payload.documents],
    )
    services["metrics_service"].record_activity(
        title="Knowledge base updated",
        detail=f"Ingested {result['document_count']} documents into {payload.knowledge_base_id}.",
        status="completed",
    )
    return KnowledgeIngestResponse(
        knowledge_base_id=payload.knowledge_base_id,
        document_count=result["document_count"],
        chunk_count=result["chunk_count"],
    )


@router.post("/upload", response_model=KnowledgeUploadResponse)
async def upload_knowledge_file(
    request: Request,
    file: UploadFile = File(...),
    knowledge_base_id: str = Form("default"),
) -> KnowledgeUploadResponse:
    """上传并导入文件."""

    suffix = file.filename.rsplit(".", 1)[-1].lower() if file.filename and "." in file.filename else ""
    if suffix not in {"pdf", "txt", "md"}:
        raise HTTPException(status_code=400, detail="Only pdf, txt and md files are supported.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    result = request.app.state.services["knowledge_service"].ingest_parsed_file(
        knowledge_base_id=knowledge_base_id,
        file_name=file.filename or "uploaded_document",
        content=content,
    )
    request.app.state.services["metrics_service"].record_activity(
        title="Document uploaded",
        detail=f"{result['file_name']} parsed and indexed into {knowledge_base_id}.",
        status="completed",
    )
    return KnowledgeUploadResponse(
        knowledge_base_id=knowledge_base_id,
        file_name=result["file_name"],
        document_count=int(result["document_count"]),
        chunk_count=int(result["chunk_count"]),
        status="completed",
        document_id=str(result.get("document_id", "")),
        embedding_status=str(result.get("embedding_status", "completed")),
    )
