import { useState } from 'react'

import { PageHeader } from '../components/PageHeader'
import { TraceTimeline } from '../components/trace/TraceTimeline'
import { api, type DiagnosticsResponse } from '../lib/api'

export function DiagnosticsPage() {
  const [question, setQuestion] = useState('')
  const [result, setResult] = useState<DiagnosticsResponse | null>(null)
  const [loading, setLoading] = useState(false)

  async function handleRun() {
    setLoading(true)
    try {
      const response = await api.runDiagnostics(question)
      setResult(response)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page">
      <PageHeader
        breadcrumb="检索实验室 / RAG Trace"
        title="检索实验室"
        meta={<span className="status-badge neutral">Trace 调试</span>}
      />

      <section className="panel">
        <div className="workflow-command-header">
          <div>
            <span className="section-label">实验输入</span>
            <h3>RAG Trace 调试</h3>
            <p>输入金融研究问题，观察 Query Rewrite、Dense/Sparse 召回、融合、Rerank 与最终 Context。</p>
          </div>
          <div className="workspace-status">
            <span className={`status-badge ${loading ? 'running' : 'completed'}`}>{loading ? '运行中' : '就绪'}</span>
            <span className="status-badge neutral">{result?.rerank_results.length ?? 0} 个重排 Chunk</span>
          </div>
        </div>

        <div className="summary-strip">
          <article className="summary-tile">
            <span>Query Rewrite</span>
            <strong>{result?.trace.query.rewrite.length ?? 0}</strong>
          </article>
          <article className="summary-tile">
            <span>Dense召回</span>
            <strong>{result?.trace.retrieval_results.dense.length ?? 0}</strong>
          </article>
          <article className="summary-tile">
            <span>Sparse召回</span>
            <strong>{result?.trace.retrieval_results.sparse.length ?? 0}</strong>
          </article>
          <article className="summary-tile">
            <span>Rerank结果</span>
            <strong>{result?.trace.rerank_results.length ?? 0}</strong>
          </article>
        </div>

        <div className="input-row">
          <textarea
            className="question-box"
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="例如：宁德时代2024年盈利增长原因是什么？"
          />
          <button className="primary-button large" disabled={loading || !question.trim()} onClick={handleRun}>
            {loading ? '运行中...' : '运行检索实验'}
          </button>
        </div>
      </section>

      <section className="panel">
        <div className="panel-title-row">
          <h3>Trace 时间线</h3>
          <span className="panel-tag">{result?.trace.latency.total_ms ?? 0} ms</span>
        </div>
        <TraceTimeline trace={result?.trace ?? null} />
      </section>
    </div>
  )
}
