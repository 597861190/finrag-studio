"""文本切片器."""

from __future__ import annotations

import re
from uuid import uuid4

from app.ingestion.document import ChunkRecord, ParsedDocument


class DocumentChunker:
    """通用金融文档切片器."""

    def __init__(self, chunk_size: int = 320, overlap: int = 40):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_document(self, document: ParsedDocument) -> list[ChunkRecord]:
        """按段落优先、长度兜底的方式切片."""

        paragraphs = [p.strip() for p in re.split(r"\n{2,}|\n", document.text) if p.strip()]
        chunks: list[ChunkRecord] = []
        buffer = ""

        def flush_buffer(index: int, text: str) -> None:
            meta = dict(document.metadata)
            meta.update(
                {
                    "document_id": document.document_id,
                    "title": document.title,
                    "chunk_index": index,
                }
            )
            chunks.append(
                ChunkRecord(
                    chunk_id=f"{document.document_id}-{uuid4().hex[:8]}",
                    document_id=document.document_id,
                    content=text,
                    metadata=meta,
                )
            )

        for paragraph in paragraphs:
            candidate = f"{buffer}\n{paragraph}".strip() if buffer else paragraph
            if len(candidate) <= self.chunk_size:
                buffer = candidate
                continue

            if buffer:
                flush_buffer(len(chunks), buffer)
                tail = buffer[-self.overlap :] if self.overlap > 0 else ""
                buffer = f"{tail}{paragraph}"
            else:
                start = 0
                while start < len(paragraph):
                    end = min(start + self.chunk_size, len(paragraph))
                    flush_buffer(len(chunks), paragraph[start:end])
                    start = max(end - self.overlap, start + 1)
                buffer = ""

        if buffer:
            flush_buffer(len(chunks), buffer)
        return chunks
