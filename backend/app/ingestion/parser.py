"""文档解析器."""

from __future__ import annotations

import re
from pathlib import Path

from app.ingestion.document import ParsedDocument, SourceDocument


class DocumentParser:
    """最小可运行文档解析器."""

    def parse_document(self, document: SourceDocument) -> ParsedDocument:
        """解析输入文档."""

        return ParsedDocument(
            document_id=document.document_id,
            title=document.title,
            text=self._clean_text(document.content),
            metadata=document.metadata,
        )

    def parse_file(self, file_name: str, content: bytes) -> ParsedDocument:
        """根据扩展名解析文件."""

        suffix = Path(file_name).suffix.lower()
        if suffix == ".pdf":
            text, page_count = self._parse_pdf(content)
        else:
            text = self._decode_text(content)
            page_count = 1
        title = Path(file_name).stem
        return ParsedDocument(
            document_id=Path(file_name).stem,
            title=title,
            text=self._clean_text(text),
            metadata={
                "source": file_name,
                "file_name": file_name,
                "file_extension": suffix.lstrip(".") or "txt",
                "document_type": suffix.lstrip(".") or "text",
                "page_count": page_count,
                "title": title,
            },
        )

    @staticmethod
    def _parse_pdf(content: bytes) -> tuple[str, int]:
        """提取 PDF 文本."""

        import io
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(content))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages), len(reader.pages)

    @staticmethod
    def _decode_text(content: bytes) -> str:
        """尽量兼容常见中文文档编码."""

        for encoding in ("utf-8-sig", "utf-8", "gb18030"):
            try:
                return content.decode(encoding)
            except UnicodeDecodeError:
                continue
        return content.decode("utf-8", errors="ignore")

    @staticmethod
    def _clean_text(text: str) -> str:
        """基础清洗."""

        lines = [line.strip() for line in text.replace("\r", "\n").split("\n")]
        compact = "\n".join(line for line in lines if line)
        compact = re.sub(r"\n{3,}", "\n\n", compact)
        compact = re.sub(r"[ \t]{2,}", " ", compact)
        return compact.strip()
