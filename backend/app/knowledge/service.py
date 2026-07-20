"""知识库服务."""

from __future__ import annotations

from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from app.ingestion.chunker import DocumentChunker
from app.ingestion.document import SourceDocument
from app.ingestion.parser import DocumentParser
from app.rag.embedding.service import EmbeddingService
from app.rag.vectorstore.service import VectorStore
from app.schemas.knowledge import KnowledgeBaseSummary


class KnowledgeService:
    """负责知识库导入与统计."""

    def __init__(
        self,
        parser: DocumentParser,
        chunker: DocumentChunker,
        embedding_service: EmbeddingService,
        vector_store: VectorStore,
    ):
        self.parser = parser
        self.chunker = chunker
        self.embedding_service = embedding_service
        self.vector_store = vector_store
        self._knowledge_bases: dict[str, dict] = {}
        self._documents: defaultdict[str, list[dict]] = defaultdict(list)

    @staticmethod
    def _utc_now() -> str:
        return datetime.now(UTC).replace(microsecond=0).isoformat()

    def bootstrap_sample_knowledge_base(self) -> None:
        """初始化示例金融知识库."""

        if "default" in self._knowledge_bases:
            return

        sample_documents = [
            {
                "title": "贵州茅台2024年度报告摘要",
                "content": (
                    "贵州茅台2024年继续聚焦高端白酒主业，直营渠道收入提升，系列酒贡献稳定增长。"
                    "公司通过数字化营销和渠道优化增强了终端掌控力，盈利能力保持行业领先。"
                    "同时，公司提示宏观消费恢复节奏、渠道库存变化和高端消费波动等风险因素。"
                ),
                "metadata": {
                    "source": "2024年度报告.pdf",
                    "document_type": "annual_report",
                    "company": "贵州茅台",
                    "industry": "白酒",
                    "date": "2024-12-31",
                },
            },
            {
                "title": "宁德时代2024年业绩说明会纪要",
                "content": (
                    "宁德时代管理层表示，2024年盈利增长主要来自动力电池出货规模扩大、储能业务放量、"
                    "产品结构优化以及原材料成本回落。海外客户拓展和技术迭代也带动了毛利率改善。"
                ),
                "metadata": {
                    "source": "业绩说明会纪要.md",
                    "document_type": "announcement",
                    "company": "宁德时代",
                    "industry": "动力电池",
                    "date": "2024-11-18",
                },
            },
            {
                "title": "新能源车行业深度研究",
                "content": (
                    "新能源汽车行业竞争格局呈现头部集中与细分创新并行的特点。整车端比亚迪、特斯拉、"
                    "理想等企业在不同价格带形成差异化竞争，电池与智能驾驶成为关键壁垒。政策层面，"
                    "以旧换新、充电基础设施建设和智能网联规范持续影响行业需求与竞争节奏。"
                ),
                "metadata": {
                    "source": "行业深度研报.pdf",
                    "document_type": "research_report",
                    "company": "",
                    "industry": "新能源汽车",
                    "date": "2024-10-10",
                },
            },
        ]

        self.ingest_documents("default", sample_documents, name="金融研究示例知识库")

    def ingest_documents(
        self,
        knowledge_base_id: str,
        documents: list[dict],
        name: str | None = None,
    ) -> dict[str, int]:
        """导入文本文档."""

        if knowledge_base_id not in self._knowledge_bases:
            self._knowledge_bases[knowledge_base_id] = {
                "knowledge_base_id": knowledge_base_id,
                "name": name or f"{knowledge_base_id} knowledge base",
                "created_at": self._utc_now(),
            }

        all_chunks: list[dict] = []
        for raw_document in documents:
            document_id = uuid4().hex[:12]
            source_document = SourceDocument(
                document_id=document_id,
                title=raw_document["title"],
                content=raw_document["content"],
                metadata=raw_document.get("metadata", {}),
            )
            parsed = self.parser.parse_document(source_document)
            chunks = self.chunker.chunk_document(parsed)
            indexed_at = self._utc_now()
            self._documents[knowledge_base_id].append(
                {
                    "document_id": document_id,
                    "title": parsed.title,
                    "source": parsed.metadata.get("source", parsed.title),
                    "document_type": parsed.metadata.get("document_type", "general"),
                    "page_count": int(parsed.metadata.get("page_count", 0) or 0),
                    "status": "completed",
                    "embedding_status": "completed",
                    "indexed_at": indexed_at,
                    "chunk_ids": [chunk.chunk_id for chunk in chunks],
                    "chunk_count": len(chunks),
                    "metadata": parsed.metadata,
                }
            )
            for chunk in chunks:
                all_chunks.append(
                    {
                        "chunk_id": chunk.chunk_id,
                        "document_id": chunk.document_id,
                        "content": chunk.content,
                        "metadata": chunk.metadata,
                        "source": "vectorstore",
                    }
                )

        vectors = self.embedding_service.embed_texts([chunk["content"] for chunk in all_chunks]) if all_chunks else []
        if all_chunks:
            self.vector_store.add_documents(knowledge_base_id, all_chunks, vectors)
        return {
            "document_count": len(documents),
            "chunk_count": len(all_chunks),
        }

    def ingest_parsed_file(
        self,
        knowledge_base_id: str,
        file_name: str,
        content: bytes,
    ) -> dict[str, int | str]:
        """导入上传文件."""

        parsed = self.parser.parse_file(file_name=file_name, content=content)
        title = parsed.metadata.get("title") or parsed.title or Path(file_name).stem
        result = self.ingest_documents(
            knowledge_base_id=knowledge_base_id,
            documents=[
                {
                    "title": title,
                    "content": parsed.text,
                    "metadata": {
                        **parsed.metadata,
                        "title": title,
                        "source": parsed.metadata.get("source", file_name),
                        "document_type": parsed.metadata.get("document_type", Path(file_name).suffix.lstrip(".") or "general"),
                    },
                }
            ],
        )
        return {
            "document_count": result["document_count"],
            "chunk_count": result["chunk_count"],
            "file_name": file_name,
            "document_id": self._documents[knowledge_base_id][-1]["document_id"],
            "embedding_status": self._documents[knowledge_base_id][-1]["embedding_status"],
        }

    def list_knowledge_bases(self) -> list[KnowledgeBaseSummary]:
        """列出知识库摘要."""

        summaries: list[KnowledgeBaseSummary] = []
        for knowledge_base_id, item in self._knowledge_bases.items():
            chunk_stats = self.vector_store.stats(knowledge_base_id)
            summaries.append(
                KnowledgeBaseSummary(
                    knowledge_base_id=knowledge_base_id,
                    name=item["name"],
                    document_count=len(self._documents.get(knowledge_base_id, [])),
                    chunk_count=chunk_stats["chunks"],
                )
            )
        return summaries

    def list_documents(self, knowledge_base_id: str = "default") -> list[dict]:
        """列出知识库文档."""

        documents: list[dict] = []
        for document in self._documents.get(knowledge_base_id, []):
            metadata = dict(document.get("metadata", {}))
            documents.append(
                {
                    "document_id": document["document_id"],
                    "knowledge_base_id": knowledge_base_id,
                    "title": document["title"],
                    "source": document.get("source", metadata.get("source", document["title"])),
                    "document_type": document.get("document_type", metadata.get("document_type", "general")),
                    "chunk_count": document.get("chunk_count", 0),
                    "page_count": int(document.get("page_count", metadata.get("page_count", metadata.get("page", 0))) or 0),
                    "embedding_status": document.get("embedding_status", "completed"),
                    "status": document.get("status", "completed"),
                    "indexed_at": document.get("indexed_at", ""),
                    "metadata": metadata,
                }
            )
        return documents

    def list_chunks(
        self,
        knowledge_base_id: str = "default",
        document_id: str | None = None,
    ) -> list[dict]:
        """列出切片明细."""

        chunks = self.vector_store.get_chunks(knowledge_base_id)
        if document_id is not None:
            chunks = [chunk for chunk in chunks if chunk.get("document_id") == document_id]
        chunks = sorted(
            chunks,
            key=lambda chunk: (
                str(chunk.get("document_id", "")),
                int(chunk.get("metadata", {}).get("chunk_index", 0) or 0),
                str(chunk.get("chunk_id", "")),
            ),
        )
        return [
            {
                "chunk_id": chunk["chunk_id"],
                "document_id": chunk["document_id"],
                "knowledge_base_id": knowledge_base_id,
                "page": int(chunk.get("metadata", {}).get("page", 0) or 0),
                "chunk_index": int(chunk.get("metadata", {}).get("chunk_index", index) or index),
                "content": chunk.get("content", ""),
                "token_count": self._estimate_tokens(chunk.get("content", "")),
                "embedding_status": "completed",
                "metadata": chunk.get("metadata", {}),
            }
            for index, chunk in enumerate(chunks)
        ]

    def total_documents(self) -> int:
        """文档总数."""

        return sum(len(documents) for documents in self._documents.values())

    def total_chunks(self) -> int:
        """切片总数."""

        return self.vector_store.stats()["chunks"]

    @staticmethod
    def _estimate_tokens(text: str) -> int:
        """估算 token 数，用于管理台展示."""

        return max(1, len(text) // 4)
