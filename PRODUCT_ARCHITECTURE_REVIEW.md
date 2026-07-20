# FinRAG Studio 产品架构重构审查

审查日期：2026-07-08  
审查对象：`finrag-studio-demo`  
审查目标：将当前项目从 RAG Demo 重构为面向金融研究场景的企业级 RAG 智能分析平台  
约束：不修改代码，仅输出产品架构方案

---

## 1. 产品定位

### 1.1 重新定义 FinRAG Studio 是什么

FinRAG Studio 应重新定义为：

**一个面向金融研究场景的企业级 RAG 智能分析平台。**

它的核心不是“帮助用户搭建 AI 应用”，而是“利用企业级金融知识库，帮助金融研究人员完成资料管理、证据检索、多轮分析、引用追踪、研究总结与质量评估”。

### 1.2 为什么它不是 Dify 类平台

FinRAG Studio 不应被设计成：

1. 低代码 AI 应用搭建平台。
2. Workflow Builder。
3. Agent Builder。
4. Prompt Studio。
5. Chatbot 创建与发布平台。

原因很直接：

1. **目标用户不同**  
   Dify 更偏向“应用构建者”与“AI 产品开发者”，而 FinRAG Studio 的第一目标用户是金融研究员、投资分析人员、知识管理员。

2. **核心任务不同**  
   Dify 的核心任务是“构建和编排 AI 应用”，而 FinRAG Studio 的核心任务是“围绕金融知识和研究任务展开分析”。

3. **产品中心不同**  
   Dify 的中心对象是 `Application / Workflow / Model / Tool`。  
   FinRAG Studio 的中心对象应是 `Knowledge Base / Document / Conversation / Citation / Research Output / Evaluation`。

4. **交互焦点不同**  
   Dify 强调灵活编排。  
   FinRAG Studio 应强调研究闭环、可追踪引用、金融文档理解、知识可靠性和分析结果可信度。

### 1.3 为什么它适合金融场景

金融研究场景对 RAG 平台有天然的高要求：

1. 文档长、结构复杂，包含财报、公告、纪要、研报、制度文件。
2. 信息密度高，表格、数字、章节关系和时间上下文都非常重要。
3. 用户不能只要“答案”，还必须要“证据”和“来源”。
4. 多轮研究经常围绕同一公司、行业、事件持续深入。
5. 输出最终会进入投研判断、汇报或内部知识沉淀，因此质量评估不能缺席。

这正是企业级金融 RAG 平台的价值所在：  
**不是帮用户做 AI 编排，而是帮用户把金融研究做得更快、更稳、更可验证。**

### 1.4 参考 Dify 与 RAGFlow，但不复制产品形态

本次重构建议只借鉴两类能力设计思想：

**参考 Dify：**

1. 知识库管理体验。
2. 对话交互体验。
3. 模型管理理念。

**不参考 Dify：**

1. Workflow Builder。
2. 应用编排平台。
3. 面向开发者的低代码平台定位。

**参考 RAGFlow：**

1. 金融文档解析。
2. 文档结构理解。
3. Citation 设计。
4. Retrieval Pipeline。
5. RAG 质量分析。

**不复制 RAGFlow：**

1. 产品命名。
2. 导航结构。
3. 所有技术配置直接暴露给终端用户的产品形态。

### 1.5 产品定义一句话

**FinRAG Studio 是一个以金融知识资产为底座、以研究工作区为核心入口、以检索智能和评估能力为保障的企业级 RAG 智能分析平台。**

---

## 2. 产品信息架构

### 2.1 当前信息架构问题

当前前端导航是：

1. Overview
2. Knowledge
3. Research
4. AI Analyst
5. Monitoring
6. Evaluation

同时项目语义上还存在：

1. Agent
2. Workflow
3. Diagnostics

当前问题主要有四个：

1. **顶层导航围绕技术能力拆分，而不是围绕研究任务拆分。**
2. **Research、Agent、Workflow 三者边界重叠。**
3. **Diagnostics / Monitoring 暴露过多底层实现细节。**
4. **缺少统一的系统治理入口。**

### 2.2 当前模块处理建议

| 当前模块 | 处理建议 | 原因 |
| --- | --- | --- |
| Overview | 保留 | 可以作为平台总览页 |
| Knowledge | 保留并升级为 Knowledge Hub | 当前过薄，但方向正确 |
| Research | 保留并升级为 Research Workspace | 应成为核心用户入口 |
| Agent | 合并/隐藏 | 不适合作为一级导航 |
| Workflow | 删除页面概念 | 不应出现 Workflow Builder 叙事 |
| Diagnostics | 合并入 Retrieval Intelligence | 应成为 RAG 分析模块，不是独立产品 |
| Monitoring | 合并为 Retrieval Intelligence 或 System 子能力 | 当前命名不准，过于偏运维 |
| Evaluation | 保留并增强 | 是平台关键能力 |
| AI Analyst | 不建议作为一级导航 | 更适合定义为高级研究模式 |

### 2.3 最终一级导航建议

建议重构为以下一级导航：

1. Overview
2. Knowledge Hub
3. Research Workspace
4. Retrieval Intelligence
5. Evaluation
6. System

### 2.4 为什么是这套导航

1. **Overview**  
   给管理者和研究负责人看平台全局状态。

2. **Knowledge Hub**  
   围绕金融资料、解析、索引和知识组织展开。

3. **Research Workspace**  
   成为研究员真正工作的主入口。

4. **Retrieval Intelligence**  
   把诊断、调试、链路验证统一收口，服务 RAG 分析与优化。

5. **Evaluation**  
   管理质量，而不是只做一页演示指标。

6. **System**  
   承接模型、服务状态、数据源状态、权限与平台配置。

### 2.5 AI Analyst 如何处理

AI Analyst 不建议保留为一级导航。

更合理的方式是：

1. 作为 `Research Workspace` 中的高级研究模式。
2. 或作为 `Research Workspace` 的“深度分析任务”能力。
3. 后端保留 Agent 编排能力，但前台不要突出成一个单独产品。

这能避免产品滑向“Agent Builder”或“Workflow 平台”的方向。

---

## 3. 每个模块职责

### 3.1 Knowledge Hub

这个模块应参考 RAGFlow 的文档管理和解析理念，但产品呈现要更金融研究化。

#### 模块目标

让知识管理员和研究团队以“金融资料资产”的方式管理知识，而不是以“上传几个文件试一下”的方式使用系统。

#### 负责内容

1. 金融资料上传。
2. 文档解析。
3. Chunk 管理。
4. 索引状态。
5. Knowledge Base 管理。

#### 页面应包含的核心对象

1. Knowledge Bases
2. Documents
3. Parsing Jobs
4. Chunks
5. Index Status

#### 关键设计原则

1. 上传入口要支持金融常见文档类型。
2. 文档层面要看到解析状态、切片数量、更新时间、来源。
3. Chunk 应可查看，但默认不把切片参数和算法名暴露给普通用户。
4. 知识库应体现业务语义，例如按行业、公司、报告类型、研究主题组织。
5. 文档解析要体现结构理解能力，而不是只强调“已向量化”。

#### 不应该暴露的内容

1. Embedding Provider 细节。
2. Vector Store 实现细节。
3. Chunk 算法配置项全量面板。
4. 检索器参数调优入口。

### 3.2 Research Workspace

这是平台的核心用户入口，不应被设计成普通 ChatGPT，也不应被设计成 Dify Chatbot Builder。

#### 模块目标

让金融研究人员围绕企业知识库开展连续、多轮、可追踪的研究分析。

#### 负责内容

1. 多轮研究对话。
2. Conversation Memory。
3. Citation。
4. Source Evidence。
5. Research Summary。

#### 与普通聊天产品的差异

1. 以研究任务为中心，而不是以闲聊为中心。
2. 强调证据链，而不是强调自然语言交互本身。
3. 支持围绕同一公司、行业、事件持续追问。
4. 输出应逐步形成研究结论或研究摘要。
5. 会话应具备“可回看、可复盘、可追踪”的研究属性。

#### 应包含的关键区域

1. 会话列表。
2. 研究主线程。
3. 证据面板。
4. 引用列表。
5. 研究摘要或结论面板。

#### 关键设计原则

1. Citation 必须是一级能力，不是附属说明。
2. Evidence 视图要支持研究员快速判断证据是否可靠。
3. Conversation Memory 要服务研究上下文，而不是做泛记忆。
4. 最终输出应支持沉淀成 `Research Summary / Research Note / Brief`。

### 3.3 Retrieval Intelligence

这个模块对应当前 Diagnostics / Monitoring 的能力，但需要重新命名和重构角色。

#### 模块目标

服务于 RAG 效果验证和研究质量调优，而不是面向普通用户开放底层调试界面。

#### 负责内容

1. Query
2. Query Rewrite
3. Retrieval
4. Rerank
5. Context
6. Answer

#### 核心价值

1. 验证系统是否真的找到了正确证据。
2. 判断 Query Rewrite 是否改善了金融语义理解。
3. 判断 Dense / Sparse / Hybrid 检索对金融问题的适配度。
4. 判断 Rerank 是否把财务关键证据提到前面。
5. 判断最终 Context 是否足够支撑回答。

#### 适用人群

1. 平台负责人。
2. 知识管理员。
3. RAG 优化人员。
4. 高级研究用户。

#### 设计原则

1. 它是“分析模块”，不是“技术演示页”。
2. 页面语言要围绕 `研究问题是否被正确支撑` 来设计。
3. 不需要暴露过多底层 provider 和实现类信息。
4. 应该支持单次链路回放和结果对比。

### 3.4 Evaluation

这个模块负责 RAG 质量评估，不应停留在手工单题运行。

#### 负责内容

1. Dataset
2. Retrieval Metrics
3. Generation Metrics
4. Citation Accuracy

#### 应该管理的对象

1. Evaluation Datasets
2. Test Cases
3. Evaluation Runs
4. Metric Snapshots
5. Regression History

#### 核心指标

1. Retrieval Recall
2. MRR
3. Citation Accuracy
4. Faithfulness
5. Answer Relevance

#### 关键设计原则

1. 评估应围绕金融问题样本展开，而不是只用几个固定示例。
2. 评估结果要能回溯到检索结果和引用行为。
3. 评估要支持版本对比，帮助知识更新后做回归验证。

### 3.5 AI Analyst

#### 是否需要保留

需要保留能力，但不建议保留为一级导航。

#### 合理定义

AI Analyst 应被定义为：

**高级研究任务执行能力。**

它适用于：

1. 跨文档综合分析。
2. 研究任务拆解。
3. 结构化数据与知识库联合分析。
4. 生成阶段性研究结论。

#### 合理归属

更适合放在：

1. `Research Workspace` 的高级模式。
2. 或 `Research Workspace` 内的“深度分析”动作。

#### 不应该做成什么

1. 不要做成 Workflow 页面。
2. 不要做成 Agent Builder。
3. 不要做成 Tool Calling 可视化平台。

---

## 4. 用户流程设计

建议将平台核心流程设计为以下闭环：

### 4.1 完整流程

1. **金融资料进入系统**  
   上传财报、公告、电话会纪要、券商研报、行业资料等。

2. **知识构建**  
   系统完成解析、结构理解、切片、索引，并归入对应知识库。

3. **用户提出研究问题**  
   研究员围绕公司、行业、事件、经营变化等提出问题。

4. **RAG 检索**  
   系统完成 Query 理解、Query Rewrite、检索、重排和上下文构建。

5. **多轮分析**  
   研究员围绕同一主题连续追问，系统保留研究上下文和证据链。

6. **生成研究结果**  
   输出带 Citation 的研究结论、摘要、阶段性分析或研究笔记。

7. **质量评估**  
   平台对检索效果、回答质量和引用准确性进行评估和回归验证。

### 4.2 角色参与

| 流程阶段 | 主要角色 |
| --- | --- |
| 金融资料进入系统 | 知识管理员 |
| 知识构建 | 系统 + 知识管理员 |
| 用户研究问题 | 金融研究员 / 投资分析人员 |
| RAG 检索 | 系统 |
| 多轮分析 | 金融研究员 |
| 生成研究结果 | 系统 + 金融研究员 |
| 质量评估 | 平台负责人 / 知识管理员 / 高级研究用户 |

### 4.3 产品逻辑重点

这一流程说明了一个关键判断：

**平台的主线不是“搭应用”，而是“从资料进入，到研究产出，再到质量验证”的研究闭环。**

---

## 5. 当前代码映射

### 5.1 Frontend 可保留、调整、删除建议

| 当前前端模块 | 建议 | 说明 |
| --- | --- | --- |
| `frontend/src/pages/DashboardPage.tsx` | 保留并重命名为 Overview | 作为平台总览页 |
| `frontend/src/pages/KnowledgePage.tsx` | 保留并升级为 Knowledge Hub | 现有上传与集合统计是基础 |
| `frontend/src/pages/ChatPage.tsx` | 保留并升级为 Research Workspace | 这是最接近目标平台核心入口的页面 |
| `frontend/src/pages/AgentPage.tsx` | 合并进 Research Workspace | 保留能力，不保留独立导航 |
| `frontend/src/pages/PlaygroundPage.tsx` | 重构为 Retrieval Intelligence | 当前诊断能力可以复用，但产品定位要改变 |
| `frontend/src/pages/EvaluationPage.tsx` | 保留并增强 | 作为评估中心 |
| `frontend/src/App.tsx` | 调整导航结构 | 需要按新 IA 重构 |
| `frontend/src/components/chat/TracePanel.tsx` | 保留并改为 Evidence / Retrieval Detail 面板 | 是 Research Workspace 与 Retrieval Intelligence 共享能力 |

### 5.2 Backend 可保留、调整、删除建议

| 当前后端模块 | 建议 | 说明 |
| --- | --- | --- |
| `backend/app/knowledge/*` | 保留 | Knowledge Hub 的基础 |
| `backend/app/ingestion/*` | 保留并增强 | 文档解析与切片基础，应继续深化金融文档理解 |
| `backend/app/chat/*` | 保留 | Research Workspace 的主服务 |
| `backend/app/rag/*` | 保留 | 整个平台的核心 RAG 能力层 |
| `backend/app/evaluation/*` | 保留并增强 | 当前已有基础评估框架 |
| `backend/app/services/metrics.py` | 保留并扩展 | 可支撑 Overview / Evaluation / System 指标 |
| `backend/app/agent/*` | 保留但降级为高级能力 | 不应单独产品化 |
| `backend/app/api/playground.py` | 保留接口能力，调整产品归属 | 对应 Retrieval Intelligence |
| `backend/app/sql/*` | 保留为高级分析支撑 | 作为 AI Analyst 内部工具，不对用户突出 |

### 5.3 应保留的现有产品资产

1. 知识上传与知识库摘要能力。
2. 多轮会话与会话记忆能力。
3. Citation 与证据展示能力。
4. Retrieval Trace 能力。
5. 单次评估运行能力。
6. Agent 高级执行能力。

### 5.4 应调整的现有产品表达

1. `AI Analyst` 从一级页面改为高级模式。
2. `Monitoring / Diagnostics` 从“技术页面”改为“Retrieval Intelligence”。
3. `Knowledge` 从上传页改为真正的知识资产中心。
4. `Research` 从通用问答页改为研究工作区。

### 5.5 应删除的页面概念

1. Workflow 页面概念。
2. Agent Builder 式表达。
3. Prompt Studio 式表达。
4. 低代码应用编排叙事。

---

## 6. 后续开发路线

### P0：先完成产品结构调整

目标：先把产品从 Demo 叙事切换到金融研究平台叙事。

1. 重构一级导航为：
   - Overview
   - Knowledge Hub
   - Research Workspace
   - Retrieval Intelligence
   - Evaluation
   - System
2. 删除 Workflow 页面概念。
3. 将 AI Analyst 收敛为 Research Workspace 内的高级模式。
4. 将 Diagnostics / Monitoring 收敛为 Retrieval Intelligence。
5. 统一产品语言，去掉 Builder / Studio / Demo 化表达。

### P1：优先强化研究核心闭环

目标：让平台真正服务金融研究，而不是只服务功能展示。

1. 强化 Research Workspace。
2. 强化 Conversation Memory。
3. 强化 Citation 展示。
4. 强化 Source Evidence 可读性。
5. 增加 Research Summary / Research Note 输出形态。
6. 将 Knowledge Hub 从上传页升级为知识资产管理页。

### P2：增强质量与平台化能力

目标：让平台可持续运营、可验证、可治理。

1. 增强 Evaluation：
   - Dataset 管理
   - 多用例评估
   - 版本对比
   - 回归跟踪
2. 增强 Retrieval Intelligence：
   - Query 到 Answer 全链路分析
   - 多次结果对比
   - 问题定位视图
3. 增强 System：
   - 模型状态
   - 索引状态
   - 数据源状态
   - 基础权限与平台配置

---

## 总结结论

当前 `finrag-studio-demo` 最大的问题不是能力不够，而是产品叙事和信息架构仍然带有明显的 RAG Demo 特征。

如果按企业级金融 RAG 智能分析平台来重构，最关键的不是继续增加页面或做低代码能力，而是完成三件事：

1. **把平台主线改成金融研究闭环。**
2. **把 Research Workspace 变成真正的核心入口。**
3. **把 Diagnostics、Agent、Evaluation 等能力重新归位，不再让产品滑向 Dify 类应用构建平台。**

最终，FinRAG Studio 不应是“做 AI 应用的平台”，而应是：

**一个围绕金融知识、研究问题、引用证据和质量评估运转的企业级 RAG 智能分析平台。**

---

## 参考资料

以下官方资料用于本次审查中的设计参考：

1. Dify Knowledge 文档  
   https://docs.dify.ai/en/cloud/use-dify/knowledge/readme
2. Dify Chatbot 文档  
   https://docs.dify.ai/en/cloud/use-dify/build/chatbot
3. Dify Key Concepts  
   https://docs.dify.ai/en/learn/key-concepts
4. RAGFlow Documentation  
   https://ragflow.io/docs/dev/
5. RAGFlow GitHub Repository  
   https://github.com/infiniflow/ragflow

本方案参考的是这些产品在知识管理、对话体验、文档理解、检索分析和引用质量上的设计理念，而不是复制它们的产品形态。
