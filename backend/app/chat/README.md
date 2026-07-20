# Chat Memory Module

本模块负责在不修改现有 RAG Core 的前提下，为 `POST /api/chat` 增加多轮会话能力。

包含：

- `conversation.py`：会话与消息数据结构
- `memory.py`：会话内存存储
- `service.py`：多轮上下文理解、查询改写、历史管理

设计原则：

- 不侵入 `app/rag/pipeline.py`
- 会话能力作为外层编排层存在
- API 对旧版单轮调用保持兼容
