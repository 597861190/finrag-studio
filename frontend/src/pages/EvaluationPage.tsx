import { useEffect, useState } from 'react'

import { PageHeader } from '../components/PageHeader'
import { TraceTimeline } from '../components/trace/TraceTimeline'
import { api, type DashboardStats, type EvaluationDataset, type EvaluationResponse } from '../lib/api'

const evaluationCases = [
  {
    id: 'maotai-2024',
    title: '公司经营分析',
    label: '贵州茅台年度经营表现',
    question: '分析贵州茅台2024年经营情况',
    groundTruth: '直营渠道收入提升，盈利能力保持行业领先',
    sourceDocument: '贵州茅台2024年度报告摘要',
    category: 'issuer_review',
  },
  {
    id: 'catl-growth',
    title: '增长归因',
    label: '宁德时代盈利增长原因',
    question: '宁德时代2024年盈利增长原因是什么',
    groundTruth: '盈利增长主要来自动力电池出货增加、储能业务放量和原材料成本回落',
    sourceDocument: '宁德时代2024年业绩说明会纪要',
    category: 'growth_attribution',
  },
  {
    id: 'ev-industry',
    title: '行业竞争格局',
    label: '新能源汽车行业分析',
    question: '分析新能源车行业竞争格局',
    groundTruth: '头部集中度提升，整车与电池企业在技术和价格带上形成差异化竞争',
    sourceDocument: '新能源汽车行业深度研究',
    category: 'sector_analysis',
  },
] as const

const experimentHistory = [
  {
    id: 'exp-ragas-001',
    knowledgeBase: 'default',
    chunkSize: 512,
    overlap: 64,
    embedding: 'BGE',
    retriever: 'Hybrid Retrieval',
    topK: 5,
    reranker: 'keyword-reranker',
    faithfulness: 0.86,
    relevancy: 0.82,
    precision: 0.78,
    recall: 0.74,
  },
  {
    id: 'exp-ragas-002',
    knowledgeBase: 'default',
    chunkSize: 1024,
    overlap: 128,
    embedding: 'BGE',
    retriever: 'Hybrid Retrieval',
    topK: 10,
    reranker: 'keyword-reranker',
    faithfulness: 0.82,
    relevancy: 0.79,
    precision: 0.72,
    recall: 0.81,
  },
  {
    id: 'exp-ragas-003',
    knowledgeBase: 'default',
    chunkSize: 512,
    overlap: 40,
    embedding: 'mock',
    retriever: 'Dense Retrieval',
    topK: 5,
    reranker: '关闭',
    faithfulness: 0.76,
    relevancy: 0.73,
    precision: 0.66,
    recall: 0.7,
  },
]

const failureCases = [
  {
    question: '跨章节解释年度盈利变化时，答案只引用了收入段落。',
    score: 0.58,
    reason: 'Context Recall 偏低，成本、渠道与风险提示 Chunk 没有同时进入上下文。',
    suggestion: '提高 top_k，增加 Sparse Retrieval 对“成本、渠道、毛利率”的权重，并开启 Rerank。',
  },
  {
    question: '行业竞争格局回答缺少政策侧证据。',
    score: 0.62,
    reason: 'Context Precision 尚可，但召回结果集中在公司经营片段，行业报告覆盖不足。',
    suggestion: '扩展测试集来源文档，按文档类型增加行业研究报告样本。',
  },
  {
    question: '答案出现“盈利能力显著改善”的泛化表述。',
    score: 0.66,
    reason: 'Faithfulness 波动，生成结果包含未被 Citation 直接支撑的判断。',
    suggestion: '收紧 Prompt，要求每个财务结论绑定 Citation，并降低 temperature。',
  },
]

const initialExperimentConfig = {
  knowledgeBase: 'default',
  chunkSize: 512,
  overlap: 64,
  embedding: 'BGE',
  retriever: 'Hybrid Retrieval',
  topK: 8,
  reranker: 'keyword-reranker',
}

function formatMetric(value?: number) {
  return Number(value ?? 0).toFixed(2)
}

export function EvaluationPage() {
  const [selectedCaseId, setSelectedCaseId] = useState<(typeof evaluationCases)[number]['id']>('maotai-2024')
  const [experimentConfig, setExperimentConfig] = useState(initialExperimentConfig)
  const [stats, setStats] = useState<DashboardStats | null>(null)
  const [datasets, setDatasets] = useState<EvaluationDataset[]>([])
  const [evaluation, setEvaluation] = useState<EvaluationResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const selectedCase = evaluationCases.find((item) => item.id === selectedCaseId) ?? evaluationCases[0]

  async function load(caseItem = selectedCase) {
    setLoading(true)
    try {
      const evaluationResult = await api.runEvaluation(caseItem.question, caseItem.groundTruth)
      const dashboardResult = await api.getDashboard()
      const datasetResult = await api.getEvaluationDatasets()
      setEvaluation(evaluationResult)
      setStats(dashboardResult)
      setDatasets(datasetResult)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void load(selectedCase)
  }, [selectedCaseId])

  const ragasMetrics = [
    {
      label: 'Faithfulness',
      description: '回答是否忠实于检索上下文',
      value: evaluation?.ragas_metrics.faithfulness ?? evaluation?.faithfulness ?? 0,
    },
    {
      label: 'Answer Relevancy',
      description: '回答是否切中用户问题',
      value: evaluation?.ragas_metrics.answer_relevancy ?? evaluation?.answer_relevancy ?? 0,
    },
    {
      label: 'Context Precision',
      description: '召回上下文中有效证据比例',
      value: evaluation?.ragas_metrics.context_precision ?? evaluation?.context_precision ?? 0,
    },
    {
      label: 'Context Recall',
      description: '标准答案证据被覆盖程度',
      value: evaluation?.ragas_metrics.context_recall ?? evaluation?.context_recall ?? 0,
    },
  ]

  return (
    <div className="page">
      <PageHeader
        breadcrumb="评估中心 / RAGAS"
        title="RAG 评估中心"
        meta={
          <>
            <span className="status-badge neutral">{evaluationCases.length} 个样本</span>
            <span className="status-badge neutral">{ragasMetrics.length} 项指标</span>
          </>
        }
      />

      <div className="summary-strip">
        {ragasMetrics.map((metric) => (
          <article className="summary-tile" key={metric.label}>
            <span>{metric.label}</span>
            <strong>{formatMetric(metric.value)}</strong>
          </article>
        ))}
      </div>

      <div className="two-column">
        <section className="panel workflow-command">
          <div className="workflow-command-header">
            <div>
              <span className="section-label">测试集管理</span>
              <h3>金融 QA 测试集</h3>
              <p>维护 QA 样本、标准答案和来源文档，用于稳定评估 RAG 回答质量。</p>
            </div>
            <div className="workspace-status">
              <span className={`status-badge ${loading ? 'running' : 'completed'}`}>{loading ? '评估中' : '已完成'}</span>
              <span className="status-badge neutral">{stats?.evaluations ?? 0} 次运行</span>
            </div>
          </div>
          <div className="dataset-case-grid">
            {evaluationCases.map((item) => (
              <button
                key={item.id}
                className={`conversation-item${selectedCaseId === item.id ? ' active' : ''}`}
                onClick={() => setSelectedCaseId(item.id)}
              >
                <div className="conversation-item-header">
                  <strong>{item.title}</strong>
                  {selectedCaseId === item.id ? <small>已选择</small> : null}
                </div>
                <span>{item.label}</span>
              </button>
            ))}
          </div>
          <div className="qa-sample-card">
            <div>
              <span>QA样本</span>
              <strong>{selectedCase.question}</strong>
            </div>
            <div>
              <span>标准答案</span>
              <strong>{selectedCase.groundTruth}</strong>
            </div>
            <div>
              <span>来源文档</span>
              <strong>{selectedCase.sourceDocument}</strong>
            </div>
          </div>
          <div className="workflow-actions">
            <button className="primary-button large" disabled={loading} onClick={() => void load(selectedCase)}>
              {loading ? '评估中...' : '运行评估'}
            </button>
          </div>
        </section>

        <section className="panel">
          <div className="panel-title-row">
            <div>
              <h3>实验配置</h3>
              <p className="panel-note">配置一次 RAG Evaluation 运行的检索与切片参数。</p>
            </div>
            <span className="panel-tag">RAGAS</span>
          </div>
          <div className="eval-config-grid">
            <label>
              <span>知识库</span>
              <select
                value={experimentConfig.knowledgeBase}
                onChange={(event) => setExperimentConfig((current) => ({ ...current, knowledgeBase: event.target.value }))}
              >
                <option value="default">default</option>
              </select>
            </label>
            <label>
              <span>Chunk Size</span>
              <input
                type="number"
                value={experimentConfig.chunkSize}
                onChange={(event) => setExperimentConfig((current) => ({ ...current, chunkSize: Number(event.target.value) }))}
              />
            </label>
            <label>
              <span>Overlap</span>
              <input
                type="number"
                value={experimentConfig.overlap}
                onChange={(event) => setExperimentConfig((current) => ({ ...current, overlap: Number(event.target.value) }))}
              />
            </label>
            <label>
              <span>Embedding</span>
              <select
                value={experimentConfig.embedding}
                onChange={(event) => setExperimentConfig((current) => ({ ...current, embedding: event.target.value }))}
              >
                <option value="BGE">BGE</option>
                <option value="mock">mock</option>
              </select>
            </label>
            <label>
              <span>Retriever</span>
              <select
                value={experimentConfig.retriever}
                onChange={(event) => setExperimentConfig((current) => ({ ...current, retriever: event.target.value }))}
              >
                <option value="Hybrid Retrieval">Hybrid Retrieval</option>
                <option value="Dense Retrieval">Dense Retrieval</option>
                <option value="Sparse Retrieval">Sparse Retrieval</option>
              </select>
            </label>
            <label>
              <span>TopK</span>
              <input
                type="number"
                value={experimentConfig.topK}
                onChange={(event) => setExperimentConfig((current) => ({ ...current, topK: Number(event.target.value) }))}
              />
            </label>
            <label>
              <span>Reranker</span>
              <select
                value={experimentConfig.reranker}
                onChange={(event) => setExperimentConfig((current) => ({ ...current, reranker: event.target.value }))}
              >
                <option value="keyword-reranker">keyword-reranker</option>
                <option value="BGE Reranker">BGE Reranker</option>
                <option value="关闭">关闭</option>
              </select>
            </label>
          </div>
        </section>
      </div>

      <section className="panel">
        <div className="panel-title-row">
          <div>
            <h3>RAGAS 评估结果</h3>
            <p className="panel-note">从忠实度、回答相关性、Context 精确率和召回率四个维度观察回答质量。</p>
          </div>
          <span className="panel-tag">{loading ? '评估中' : '已更新'}</span>
        </div>
        <div className="ragas-metric-grid">
          {ragasMetrics.map((metric) => (
            <article className="ragas-metric-card" key={metric.label}>
              <div className="ragas-metric-card-header">
                <strong>{metric.label}</strong>
                <span>{formatMetric(metric.value)}</span>
              </div>
              <p>{metric.description}</p>
              <div className="metric-bar">
                <span style={{ width: `${Math.min(100, Math.max(0, metric.value * 100))}%` }} />
              </div>
            </article>
          ))}
        </div>
      </section>

      <div className="two-column">
        <section className="panel">
          <div className="panel-title-row">
            <h3>评估摘要</h3>
            <span className="panel-tag">{loading ? '评估中' : '已完成'}</span>
          </div>
          <div className="definition-list">
            <div>
              <span>样例</span>
              <strong>{selectedCase.title}</strong>
            </div>
            <div>
              <span>样例标签</span>
              <strong>{selectedCase.label}</strong>
            </div>
            <div>
              <span>MRR</span>
              <strong>{evaluation?.mrr ?? 0}</strong>
            </div>
            <div>
              <span>知识库数量</span>
              <strong>{stats?.knowledge_bases ?? 0}</strong>
            </div>
            <div>
              <span>评估次数</span>
              <strong>{stats?.evaluations ?? 0}</strong>
            </div>
            <div>
              <span>来源文档</span>
              <strong>{selectedCase.sourceDocument}</strong>
            </div>
          </div>
        </section>

        <section className="panel">
          <div className="panel-title-row">
            <h3>实验历史</h3>
            <span className="panel-tag">参数对比</span>
          </div>
          <table className="data-table">
            <thead>
              <tr>
                <th>实验</th>
                <th>参数</th>
                <th>忠实度</th>
                <th>相关性</th>
                <th>Context</th>
              </tr>
            </thead>
            <tbody>
              {experimentHistory.map((item) => (
                <tr key={item.id}>
                  <td>{item.id}</td>
                  <td>
                    chunk={item.chunkSize} / overlap={item.overlap} / topK={item.topK} / rerank={item.reranker}
                  </td>
                  <td>{item.faithfulness}</td>
                  <td>{item.relevancy}</td>
                  <td>{item.precision} / {item.recall}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      </div>

      <div className="two-column">
        <section className="panel">
          <div className="panel-title-row">
            <h3>测试集预览</h3>
            <span className="panel-tag">{datasets[0]?.cases.length ?? 0} 条样例</span>
          </div>
          <table className="data-table">
            <thead>
              <tr>
                <th>QA样本</th>
                <th>标准答案</th>
                <th>来源文档</th>
              </tr>
            </thead>
            <tbody>
              {evaluationCases.map((item) => (
                <tr key={item.id}>
                  <td>
                    <strong>{item.question}</strong>
                    <div className="table-detail">{item.category}</div>
                  </td>
                  <td>{item.groundTruth}</td>
                  <td>{item.sourceDocument}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>

        <section className="panel">
          <div className="panel-title-row">
            <h3>失败案例分析</h3>
            <span className="panel-tag">低分样例</span>
          </div>
          <div className="table-list">
            {failureCases.map((item) => (
              <article className="failure-case-card" key={item.question}>
                <div className="failure-case-header">
                  <strong>{item.question}</strong>
                  <span className="status-badge error">低分 {item.score}</span>
                </div>
                <p>原因：{item.reason}</p>
                <small>优化建议：{item.suggestion}</small>
              </article>
            ))}
          </div>
        </section>
      </div>

      <section className="panel">
        <div className="panel-title-row">
          <div>
            <h3>实验运行 Trace</h3>
            <p className="panel-note">关联本次评估运行的 RAG 调用链路，用于定位低分来源。</p>
          </div>
          <span className="panel-tag">{evaluation?.trace.trace_id ?? '等待运行'}</span>
        </div>
        <TraceTimeline trace={evaluation?.trace ?? null} compact />
      </section>

      <div className="two-column">
        <section className="panel">
          <div className="panel-title-row">
            <h3>召回证据</h3>
            <span className="panel-tag">{evaluation?.retrieval_chunks.length ?? 0} 个 Chunk</span>
          </div>
          <div className="table-list">
            {(evaluation?.retrieval_chunks ?? []).map((chunk, index) => (
              <article className="list-row vertical diagnostics-item" key={`${String(chunk.chunk_id ?? 'chunk')}-${index}`}>
                <div className="diagnostics-item-header">
                  <strong>{String(chunk.chunk_id ?? '-')}</strong>
                  <small>{String(chunk.rerank_score ?? chunk.score ?? '-')}</small>
                </div>
                <p>{String(chunk.content ?? '')}</p>
                <small>来源：{String(chunk.source ?? '-')}</small>
              </article>
            ))}
          </div>
        </section>

        <section className="panel answer-panel">
          <div className="panel-title-row">
            <h3>回答复核</h3>
            <span className="panel-tag">{evaluation?.citations.length ?? 0} 条 Citation</span>
          </div>
          <pre className="answer-text">{evaluation?.answer || '运行评估后将在这里展示回答。'}</pre>
          <div className="citation-list">
            {(evaluation?.citations ?? []).map((citation) => (
              <article className="citation-card" key={citation.chunk_id}>
                <div className="citation-index">[{citation.index}]</div>
                <div>
                  <h4>{citation.title || citation.source}</h4>
                  <p>{citation.snippet}</p>
                  <small>{citation.source}</small>
                </div>
              </article>
            ))}
          </div>
        </section>
      </div>
    </div>
  )
}
