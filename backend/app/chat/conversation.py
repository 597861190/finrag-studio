"""会话与消息模型."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


def utc_now_iso() -> str:
    """返回 UTC ISO 时间."""

    return datetime.now(timezone.utc).isoformat()


@dataclass(slots=True)
class ChatMessage:
    """单条消息."""

    role: str
    content: str
    timestamp: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> dict[str, str]:
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp,
        }


@dataclass(slots=True)
class Conversation:
    """会话实体."""

    conversation_id: str
    title: str
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)
    messages: list[ChatMessage] = field(default_factory=list)

    def add_message(self, role: str, content: str) -> ChatMessage:
        """追加消息."""

        message = ChatMessage(role=role, content=content)
        self.messages.append(message)
        self.updated_at = message.timestamp
        return message

    def to_summary(self) -> dict[str, str | int]:
        """会话摘要."""

        return {
            "conversation_id": self.conversation_id,
            "title": self.title,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "message_count": len(self.messages),
        }

    def to_dict(self) -> dict[str, object]:
        """完整序列化."""

        return {
            "conversation_id": self.conversation_id,
            "title": self.title,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "messages": [message.to_dict() for message in self.messages],
        }
