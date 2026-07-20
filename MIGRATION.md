# FinRAG Studio Demo Migration Plan

## 1. 目标

本阶段目标是从 `trading_system/data_lake` 中抽取成熟的 RAG 核心能力，重构为 `finrag-studio-demo` 自身可维护、可开源、可独立部署的实现。

约束如下：

- 不修改 `trading_system`
- 不通过 `PYTHONPATH`、软链接或本地路径引用旧项目
- 不保留交易业务耦合逻辑
- 最终仓库需支持 `git clone` 后独立运行
- 所有核心能力必须迁移到 `finrag-studio-demo/backend/app/...`

---

## 2. 迁移原则

### 2.1 直接迁移

适用于已经具备明确抽象边界、与交易业务弱耦合、主要承担 RAG 基础能力的模块。

处理方式：

- 复制源码到新项目
- 调整包路径
- 替换配置读取方式
- 保留核心算法与数据结构

### 2.2 重构迁移

适用于能力可复用，但当前实现绑定了旧目录结构、旧模型定义、旧配置风格或内部调用链的模块。

处理方式：

- 保留核心逻辑
- 重新定义接口
- 收敛依赖
- 统一为 FinRAG Studio Demo 的模块边界

### 2.3 重新开发

适用于旧项目中不存在、只有占位实现、或明显不适合开源 Demo 的部分。

处理方式：

- 按 Demo 目标重新实现
- 保持最小可运行闭环

### 2.4 明确废弃

适用于交易业务强耦合、与金融知识库 Demo 无关、或会破坏项目独立性的部分。

---

## 3. 源项目扫描结论

当前最有价值、最适合迁移的代码集中在：

- `trading_system/data_lake/chunking`
- `trading_system/data_lake/preprocess`
- `trading_system/data_lake/embedding`
- `trading_system/data_lake/vectorstore`
- `trading_system/data_lake/retrieval`
- `trading_system/data_lake/reranker`
- `trading_system/data_lake/context`
- `trading_system/data_lake/inference`

不建议直接复用的部分：

- `trading_system/api/routes/rag.py`
- `trading_system/services/rag_service.py`
- `trading_system/api/routes/agent.py`
- `trading_system/services/agent_service.py`
- `trading_system/frontend`

原因：

- 这些实现偏业务壳层或占位实现，不是稳定的 RAG Core
- 旧前端是交易系统页面，不适合作为独立开源 Demo 复用

---

## 4. 迁移目标目录

目标项目结构中的 RAG 核心落点如下：

```text
finrag-studio-demo/
├── backend/
│   └── app/
│       ├── api/
│       ├── rag/
│       │   ├── embedding/
│       │   ├── retrieval/
│       │   ├── reranker/
│       │   ├── context/
│       │   └── generation/
│       ├── ingestion/
│       │   ├── parser/
│       │   └── chunker/
│       ├── knowledge/
│       │   └── vector_store.py
│       ├── agent/
│       │   └── tools/
│       └── sql/
├── frontend/
├── docker-compose.yml
└── README.md
```

---

## 5. 可直接迁移模块

以下模块建议以“复制 + 改包路径 + 改配置”的方式快速迁移。

### 5.1 Embedding

源路径：

- `trading_system/data_lake/embedding/service.py`
- `trading_system/data_lake/embedding/pipeline.py`
- `trading_system/data_lake/embedding/models.py`
- `trading_system/data_lake/embedding/config.py`
- `trading_system/data_lake/embedding/batch.py`
- `trading_system/data_lake/embedding/cache.py`
- `trading_system/data_lake/embedding/reader.py`
- `trading_system/data_lake/embedding/storage.py`
- `trading_system/data_lake/embedding/providers/base.py`
- `trading_system/data_lake/embedding/providers/bge.py`
- `trading_system/data_lake/embedding/providers/openai.py`

迁移目标：

- `backend/app/rag/embedding/`

保留原因：

- 已具备 provider 抽象
- 支持本地 BGE 与 OpenAI 兼容模式
- 批处理和缓存结构较完整

迁移动作：

- 统一导入路径到 `app.rag.embedding`
- 去掉对旧 `data_lake` 包名的依赖
- 将配置改为读取 Demo 项目环境变量

### 5.2 Vector Store

源路径：

- `trading_system/data_lake/vectorstore/pipeline.py`
- `trading_system/data_lake/vectorstore/models.py`
- `trading_system/data_lake/vectorstore/config.py`
- `trading_system/data_lake/vectorstore/providers/base.py`
- `trading_system/data_lake/vectorstore/providers/qdrant.py`
- `trading_system/data_lake/vectorstore/utils/converter.py`
- `trading_system/data_lake/vectorstore/utils/validator.py`
- `trading_system/data_lake/vectorstore/utils/batcher.py`

迁移目标：

- `backend/app/knowledge/vector_store.py`
- `backend/app/rag/retrieval/` 中需要的适配代码

保留原因：

- 已有 Qdrant provider
- 数据校验与批量写入逻辑可复用

迁移动作：

- 将 provider 能力整合为项目统一 `vector_store` 服务
- 将 collection 命名改为知识库维度

### 5.3 Retrieval

源路径：

- `trading_system/data_lake/retrieval/service.py`
- `trading_system/data_lake/retrieval/models.py`
- `trading_system/data_lake/retrieval/config.py`
- `trading_system/data_lake/retrieval/dense/vector_search.py`
- `trading_system/data_lake/retrieval/dense/in_memory.py`
- `trading_system/data_lake/retrieval/sparse/bm25.py`
- `trading_system/data_lake/retrieval/fusion/rrf.py`
- `trading_system/data_lake/retrieval/fusion/weighted.py`
- `trading_system/data_lake/retrieval/filter/metadata_filter.py`

迁移目标：

- `backend/app/rag/retrieval/`

保留原因：

- 已具备 Hybrid Retrieval 主干
- 包含向量召回、BM25、融合与元数据过滤
- 适合直接形成 Playground 展示链路

迁移动作：

- 提炼统一的 `retrieve(query, filters, top_k)` 接口
- 明确返回检索中间结果，便于前端展示

### 5.4 Query 处理

源路径：

- `trading_system/data_lake/retrieval/query/normalize.py`
- `trading_system/data_lake/retrieval/query/rewrite.py`
- `trading_system/data_lake/retrieval/query/intent.py`
- `trading_system/data_lake/retrieval/query/expand.py`
- `trading_system/data_lake/retrieval/query/parser.py`

迁移目标：

- `backend/app/rag/retrieval/`

保留原因：

- 对后续 Playground 的 Query Rewrite 展示很有价值
- 可以支撑金融问答中的公司名、行业词、时间词预处理

### 5.5 Reranker

源路径：

- `trading_system/data_lake/reranker/service.py`
- `trading_system/data_lake/reranker/models.py`
- `trading_system/data_lake/reranker/config.py`
- `trading_system/data_lake/reranker/utils/batcher.py`
- `trading_system/data_lake/reranker/utils/score_normalizer.py`
- `trading_system/data_lake/reranker/providers/base.py`
- `trading_system/data_lake/reranker/providers/bge.py`
- `trading_system/data_lake/reranker/providers/cross_encoder.py`

迁移目标：

- `backend/app/rag/reranker/`

保留原因：

- 已有标准 rerank 抽象
- 适合直接接入 BGE-reranker

### 5.6 Context Builder

源路径：

- `trading_system/data_lake/context/service.py`
- `trading_system/data_lake/context/models.py`
- `trading_system/data_lake/context/config.py`
- `trading_system/data_lake/context/selectors/*`
- `trading_system/data_lake/context/compressors/*`
- `trading_system/data_lake/context/assemblers/*`
- `trading_system/data_lake/context/prompt/*`
- `trading_system/data_lake/context/citation/*`

迁移目标：

- `backend/app/rag/context/`

保留原因：

- 这是“回答质量 + 引用可解释性”的关键模块
- 已具备上下文选择、拼装、引用处理能力

### 5.7 Generation / Inference

源路径：

- `trading_system/data_lake/inference/service.py`
- `trading_system/data_lake/inference/models.py`
- `trading_system/data_lake/inference/config.py`
- `trading_system/data_lake/inference/providers/base.py`
- `trading_system/data_lake/inference/providers/router.py`
- `trading_system/data_lake/inference/providers/deepseek.py`
- `trading_system/data_lake/inference/providers/openai.py`
- `trading_system/data_lake/inference/citation/injector.py`
- `trading_system/data_lake/inference/streaming/collector.py`

迁移目标：

- `backend/app/rag/generation/`

保留原因：

- 已支持 OpenAI 兼容调用抽象
- DeepSeek 适合当前 Demo 的外部模型方案

---

## 6. 需要重构迁移的模块

以下模块能力可以保留，但不能原样迁移。

### 6.1 Chunking

源路径：

- `trading_system/data_lake/chunking/pipeline.py`
- `trading_system/data_lake/chunking/router.py`
- `trading_system/data_lake/chunking/models.py`
- `trading_system/data_lake/chunking/base.py`
- `trading_system/data_lake/chunking/report_chunker.py`
- `trading_system/data_lake/chunking/financial_chunker.py`
- `trading_system/data_lake/chunking/news_chunker.py`

问题：

- 当前实现与旧数据类型分类方式绑定较深
- 目录结构与新项目 `ingestion/chunker` 不一致
- 面试 Demo 更需要“通用文档切片 + 金融文档增强”而不是旧项目内部路由

重构目标：

- 迁移核心切片策略
- 统一收口为 `backend/app/ingestion/chunker/`
- 暴露简洁接口：
  - `chunk_document(document, strategy, metadata)`

### 6.2 Preprocess / Metadata

源路径：

- `trading_system/data_lake/preprocess/pipeline.py`
- `trading_system/data_lake/preprocess/models.py`
- `trading_system/data_lake/preprocess/cleaner.py`
- `trading_system/data_lake/preprocess/deduplicator.py`
- `trading_system/data_lake/preprocess/metadata.py`
- `trading_system/data_lake/preprocess/formatter.py`
- `trading_system/data_lake/preprocess/tokenizer.py`
- `trading_system/data_lake/preprocess/config.py`

问题：

- 旧 metadata 结构并未围绕“知识库 + 文档 + chunk”产品模型设计
- 部分处理逻辑偏内部流水线，不适合直接对外暴露

重构目标：

- 放入 `backend/app/ingestion/parser/` 与 `backend/app/ingestion/chunker/`
- 提炼出统一 metadata 结构：

```json
{
  "knowledge_base_id": "",
  "document_id": "",
  "document_type": "",
  "title": "",
  "company": "",
  "industry": "",
  "date": "",
  "source": "",
  "page": 0,
  "chunk_index": 0
}
```

### 6.3 数据模型

源路径：

- `trading_system/data_lake/models.py`

问题：

- 旧模型更偏底层流水线对象
- 缺少面向产品 API 的 DTO 边界

重构目标：

- 拆成：
  - Ingestion models
  - Knowledge models
  - Retrieval models
  - Chat models

### 6.4 RAG Pipeline 总装配

涉及源路径：

- `trading_system/data_lake/pipeline.py`
- `trading_system/data_lake/*/service.py`

问题：

- 旧项目是能力集合，不是一个为 Chat / Playground / Agent 暴露的统一后端服务

重构目标：

- 在新项目新增统一编排层：
  - `backend/app/rag/pipeline.py`
- 标准链路：
  - Query Understanding
  - Query Rewrite
  - Hybrid Retrieval
  - Reranker
  - Context Builder
  - Generation
  - Citation

---

## 7. 需要重新开发的模块

这些能力在旧项目中不存在，或现有实现不适合独立 Demo。

### 7.1 FastAPI 接口层

新建：

- `backend/app/api/`

需要提供：

- 知识库管理接口
- 文档上传接口
- 文档处理状态接口
- RAG Chat 接口
- Retrieval Playground 接口
- Agent 接口
- NL2SQL 接口

### 7.2 前端 React Demo

新建：

- `frontend/`

页面：

- Dashboard
- Knowledge
- Chat
- Playground
- Agent

原因：

- 旧前端为交易系统 UI，不适合作为独立 GitHub Demo

### 7.3 Agent

新建：

- `backend/app/agent/`
- `backend/app/agent/tools/`

包含最小工具：

- `rag_search`
- `company_query`

原因：

- 旧 Agent 逻辑绑定交易研究业务，不适合直接迁移

### 7.4 NL2SQL

新建：

- `backend/app/sql/`

能力：

- 自然语言转 SQL
- 执行只读查询
- 返回结构化结果

原因：

- 旧项目没有可直接复用的 NL2SQL 实现

### 7.5 Docker 与部署脚手架

新建：

- `docker-compose.yml`
- `.env.example`
- `backend/Dockerfile`
- `frontend/Dockerfile`

---

## 8. 明确不迁移的模块

以下内容必须排除，避免新项目对旧系统产生隐式依赖。

### 8.1 交易业务模块

不迁移：

- `trading_system/services/*` 中交易研究业务服务
- `trading_system/backend/tools/*` 中交易工具
- `trading_system/api/routes/*` 中交易业务接口

原因：

- 与金融知识库 Demo 不同层级
- 会引入业务耦合与额外依赖

### 8.2 旧前端页面

不迁移：

- `trading_system/frontend/src/pages/*`
- `trading_system/frontend/src/modules/*`

原因：

- 页面信息架构与目标产品不一致

### 8.3 本地数据路径依赖

不迁移：

- 任何直接读取 `trading_system/data/...` 的路径常量

替代策略：

- 新项目内置 `data/sample/`
- 或通过上传接口导入文档

### 8.4 非必要 benchmark / ingestion 外围逻辑

谨慎排除：

- `trading_system/data_lake/benchmark/*`
- `trading_system/data_lake/ingestion/*`
- `trading_system/data_lake/normalization/*`

原因：

- 不是当前 Demo 的最短闭环所必需

---

## 9. 依赖替换与兼容策略

迁移后需要把依赖统一到新项目自身。

### 9.1 保留的关键依赖

- `fastapi`
- `uvicorn`
- `qdrant-client`
- `redis`
- `rank-bm25`
- `jieba`
- `numpy`
- `pydantic`
- `openai`
- `sentence-transformers`
- `python-multipart`

### 9.2 可选依赖

- `transformers`
- `torch`
- `pypdf`
- `beautifulsoup4`
- `markdown`

### 9.3 替换策略

- 旧配置类统一改为读取 `.env`
- 旧 provider 注册逻辑改为新项目内的 provider registry
- 旧路径常量改为相对项目根目录配置

---

## 10. 包路径重构规则

迁移时必须执行以下重构：

### 10.1 旧包名替换

示例：

- `data_lake.embedding` -> `app.rag.embedding`
- `data_lake.retrieval` -> `app.rag.retrieval`
- `data_lake.reranker` -> `app.rag.reranker`
- `data_lake.context` -> `app.rag.context`
- `data_lake.inference` -> `app.rag.generation`
- `data_lake.chunking` -> `app.ingestion.chunker`
- `data_lake.preprocess` -> `app.ingestion.parser`

### 10.2 配置入口统一

新增统一配置源：

- `backend/app/core/config.py`

由此读取：

- Qdrant 配置
- Redis 配置
- DeepSeek API Key
- Embedding provider 配置
- Reranker provider 配置

### 10.3 模型边界统一

避免不同模块各自维护重复的 `Document`、`Chunk`、`RetrievalResult` 定义。

建议拆分：

- `app/models/knowledge.py`
- `app/models/retrieval.py`
- `app/models/chat.py`

---

## 11. 推荐迁移顺序

### Phase 1: 抽取 RAG Core

目标：

- 完成本文件定义的迁移边界
- 将核心代码复制到新项目骨架

产出：

- `MIGRATION.md`
- 初始目录结构

### Phase 2: 独立 Backend

目标：

- 打通上传 -> 解析 -> 切片 -> embedding -> 向量写入
- 打通 retrieval -> rerank -> context -> generation

优先级：

- 先跑通单知识库闭环

### Phase 3: React Demo

目标：

- 完成 Knowledge / Chat / Playground 页面

### Phase 4: Agent + NL2SQL

目标：

- 完成金融问答工具调用 Demo
- 完成最小 SQL 示例库

### Phase 5: Docker

目标：

- 支持 `docker compose up`

---

## 12. 本阶段结论

最快的独立化路径不是复用 `trading_system` 的 API 或前端，而是直接抽取 `data_lake` 中已经成熟的底层 RAG 能力，围绕它重建一层更轻、更适合面试展示的产品壳。

本次迁移建议采用：

- 核心算法模块直接迁移
- 数据模型与接口层重构
- Agent / NL2SQL / 前端 / Docker 重新开发

这样可以同时满足：

- 快速交付可运行 Demo
- 保持项目独立
- 保留足够多的工程深度用于面试展示

