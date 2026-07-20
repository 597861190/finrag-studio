"""多轮聊天编排服务."""

from __future__ import annotations

import re

from app.chat.conversation import Conversation
from app.chat.memory import ConversationMemory
from app.rag.pipeline import RAGPipeline


FOLLOW_UP_HINTS = ("同比", "环比", "变化原因", "为什么", "原因", "它", "这家公司", "上一轮", "继续")
COMPANY_NAMES = ("贵州茅台", "宁德时代", "比亚迪")


class ConversationService:
    """基于会话历史包装现有 RAGPipeline."""

    def __init__(self, memory: ConversationMemory, pipeline: RAGPipeline):
        self.memory = memory
        self.pipeline = pipeline

    def chat(
        self,
        query: str,
        session_id: str | None = None,
        knowledge_base_id: str = "default",
        top_k: int = 8,
    ) -> dict[str, object]:
        """执行多轮对话."""

        conversation = self.memory.get_or_create(
            conversation_id=session_id,
            title=self._build_title(query),
        )
        contextual_query = self._build_contextual_query(query, conversation)
        conversation.add_message(role="user", content=query)

        result = self.pipeline.query(
            question=contextual_query,
            knowledge_base_id=knowledge_base_id,
            top_k=top_k,
        )
        conversation.add_message(role="assistant", content=result["answer"])

        retrieval_trace = {
            "original_query": query,
            "contextual_query": contextual_query,
            "query_rewrite": result["retrieval"]["rewrites"],
            "retrieved_documents": result["debug"]["retrieval_candidates"],
            "rerank_results": result["debug"]["rerank_results"],
            "citations": result["citations"],
        }
        trace = dict(result["trace"])
        trace["query"] = {
            **trace["query"],
            "original": query,
            "contextual": contextual_query,
        }
        return {
            "session_id": conversation.conversation_id,
            "answer": result["answer"],
            "citations": result["citations"],
            "history": [message.to_dict() for message in conversation.messages],
            "retrieval_trace": retrieval_trace,
            "retrieval": result["retrieval"],
            "trace": trace,
        }

    def list_conversations(self) -> list[dict[str, object]]:
        """返回会话摘要列表."""

        return [conversation.to_summary() for conversation in self.memory.list_conversations()]

    def get_conversation(self, conversation_id: str) -> dict[str, object] | None:
        """返回单个会话."""

        conversation = self.memory.get(conversation_id)
        return conversation.to_dict() if conversation else None

    @staticmethod
    def _build_title(query: str) -> str:
        cleaned = re.sub(r"\s+", " ", query).strip()
        return cleaned[:24] if cleaned else "新会话"

    def _build_contextual_query(self, query: str, conversation: Conversation) -> str:
        """根据上一轮上下文补全追问."""

        normalized = query.strip()
        if not conversation.messages:
            return normalized
        if len(normalized) > 18 and not any(hint in normalized for hint in FOLLOW_UP_HINTS):
            return normalized

        last_user_messages = [message.content for message in conversation.messages if message.role == "user"]
        last_user = last_user_messages[-1] if last_user_messages else ""
        topic = self._extract_topic(last_user or conversation.title)
        if topic and topic not in normalized:
            return f"基于{topic}，回答：{normalized}"
        if last_user and last_user != normalized:
            return f"延续上一轮问题“{last_user}”，继续回答：{normalized}"
        return normalized

    @staticmethod
    def _extract_topic(text: str) -> str:
        for company in COMPANY_NAMES:
            if company in text:
                year_match = re.search(r"20\d{2}", text)
                if year_match:
                    return f"{company}{year_match.group(0)}年业绩"
                return company
        return text[:18].strip()
