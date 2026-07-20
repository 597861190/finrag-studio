# FinRAG Studio

FinRAG Studio 是一个面向金融研究场景的 AI 知识平台，聚焦企业知识库管理、检索增强问答、研究工作流执行，以及 RAG 质量监控。

这个项目从原有交易系统中的知识服务能力抽离而来，重构为可独立运行的金融 RAG 平台。它保留了完整的检索链路可观测性，同时以更接近真实企业产品的方式组织前后端体验。

## 产品能力

- `Overview`：系统总览，展示知识基础设施、检索质量、系统健康与近期活动
- `Knowledge`：上传 PDF、TXT、Markdown 文档并完成解析、切片、向量化和索引
- `Research`：支持多轮上下文的金融研究工作区，返回回答、引用和检索轨迹
- `Workflow`：基于 LangGraph 的研究代理执行页面，展示 Planner、Tool Calling 与最终生成
- `Diagnostics`：拆解 Query Rewrite、Dense Retrieval、Sparse Retrieval、Fusion、Rerank、Context
- `Evaluation`：运行金融 QA 样例评估，观察 Recall、MRR、Citation Accuracy、Faithfulness

## 技术架构

### Backend

- `FastAPI`：提供知识库、研究对话、工作流、诊断与评估接口
- `Ingestion`：负责 PDF / TXT / Markdown 解析、文档对象构建与切片
- `RAG Pipeline`：包含 Embedding、Hybrid Retrieval、Reranker、Context Builder、LLM Generation
- `Agent Layer`：基于 `LangGraph` 组织金融研究工作流
- `Evaluation Service`：输出检索与生成质量指标

### Frontend

- `React + TypeScript + Vite`
- 企业知识平台风格导航与工作区布局
- 多轮研究会话、证据面板、工作流时间线、检索诊断可视化

## RAG Pipeline

```text
Document
  -> Parser
  -> Chunker
  -> Embedding
  -> Vector Store

Query
  -> Query Normalization
  -> Query Rewrite
  -> Dense Retrieval
  -> Sparse Retrieval
  -> Fusion
  -> Rerank
  -> Context Builder
  -> LLM Generation
  -> Citation
```

## Agent Workflow

```text
START
  -> Planner
  -> Tool Selection
  -> Tool Execution
      -> rag_search
      -> financial_query
  -> Answer Generation
  -> END
```

## 项目结构

```text
finrag-studio-demo/
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   ├── api/
│   │   ├── chat/
│   │   ├── evaluation/
│   │   ├── ingestion/
│   │   ├── knowledge/
│   │   ├── rag/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── sql/
│   └── tests/
├── frontend/
│   └── src/
└── MIGRATION.md
```

## 本地运行

### Backend

```bash
cd /Users/wangwenjie/workerspace/finrag-studio-demo/backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

### Frontend

```bash
cd /Users/wangwenjie/workerspace/finrag-studio-demo/frontend
npm install
cp .env.example .env
npm run dev
```

默认地址：

- Frontend: `http://127.0.0.1:5173`
- Backend: `http://127.0.0.1:8000`

## 核心接口

- `GET /health`
- `GET /api/dashboard`
- `GET /api/knowledge`
- `POST /api/knowledge/upload`
- `POST /api/chat`
- `GET /api/chat/sessions`
- `GET /api/chat/sessions/{session_id}`
- `POST /api/agent/chat`
- `POST /api/diagnostics`
- `POST /api/evaluation/run`

兼容路径：

- `POST /api/playground` 仍然保留，用于兼容旧版检索调试调用

## 配置说明

Backend `.env` 关键变量：

- `EMBEDDING_PROVIDER=mock`
- `LLM_PROVIDER=mock`
- `DEEPSEEK_API_KEY=`
- `ENABLE_SAMPLE_KB=true`

Frontend `.env`：

- `VITE_API_BASE_URL=http://127.0.0.1:8000`

## 测试

Backend:

```bash
cd /Users/wangwenjie/workerspace/finrag-studio-demo/backend
./.venv/bin/python -m pytest
```

Frontend:

```bash
cd /Users/wangwenjie/workerspace/finrag-studio-demo/frontend
npm run build
```

## 当前状态

- 已具备独立运行的金融 RAG 后端
- 已完成企业平台风格前端导航与工作区重构
- 已支持多轮研究会话、检索诊断、工作流执行与质量评估
- 仍可继续补充 Docker Compose、真实模型 Provider 与生产级持久化
