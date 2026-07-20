"""Context builder."""

from __future__ import annotations

from app.schemas.rag import Citation


class ContextBuilder:
    """将重排结果组装为上下文和引用."""

    def __init__(self, max_chunks: int = 4, max_chars: int = 2400):
        self.max_chunks = max_chunks
        self.max_chars = max_chars

    def build(self, chunks: list[dict]) -> dict[str, object]:
        """构建上下文."""

        selected = chunks[: self.max_chunks]
        citations: list[Citation] = []
        parts: list[str] = []
        current_chars = 0

        for index, chunk in enumerate(selected, start=1):
            title = chunk.get("metadata", {}).get("title", "")
            source = chunk.get("metadata", {}).get("source", title)
            snippet = chunk.get("content", "").strip()
            block = f"[{index}] {title}\n{snippet}"
            if current_chars + len(block) > self.max_chars:
                break
            current_chars += len(block)
            parts.append(block)
            citations.append(
                Citation(
                    index=index,
                    chunk_id=chunk["chunk_id"],
                    document_id=chunk["document_id"],
                    title=title,
                    source=source,
                    snippet=snippet[:180],
                )
            )

        return {
            "context": "\n\n".join(parts),
            "citations": citations,
            "chunks": selected[: len(citations)],
        }
