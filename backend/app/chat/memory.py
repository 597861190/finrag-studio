"""会话内存存储."""

from __future__ import annotations

from collections import OrderedDict
from uuid import uuid4

from app.chat.conversation import Conversation


class ConversationMemory:
    """进程内会话存储."""

    def __init__(self):
        self._conversations: OrderedDict[str, Conversation] = OrderedDict()

    def create_conversation(self, title: str = "新会话") -> Conversation:
        """创建新会话."""

        conversation = Conversation(
            conversation_id=uuid4().hex[:12],
            title=title,
        )
        self._conversations[conversation.conversation_id] = conversation
        return conversation

    def get_or_create(self, conversation_id: str | None, title: str) -> Conversation:
        """获取或创建会话."""

        if conversation_id and conversation_id in self._conversations:
            return self._conversations[conversation_id]
        return self.create_conversation(title=title)

    def get(self, conversation_id: str) -> Conversation | None:
        """获取单个会话."""

        return self._conversations.get(conversation_id)

    def list_conversations(self) -> list[Conversation]:
        """按更新时间倒序列出会话."""

        return sorted(
            self._conversations.values(),
            key=lambda item: item.updated_at,
            reverse=True,
        )
