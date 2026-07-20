import type { ChatResponse, RAGTrace } from '../../lib/api'
import { TraceTimeline } from '../trace/TraceTimeline'

type TracePanelProps = {
  result: ChatResponse | null
}

function formatSeconds(ms: number) {
  if (!ms) return '0ms'
  if (ms < 1000) return `${ms}ms`
  return `${(ms / 1000).toFixed(1)}s`
}

function getTraceSummary(trace?: RAGTrace | null) {
  const dense = trace?.retrieval_results.dense.length ?? 0
  const sparse = trace?.retrieval_results.sparse.length ?? 0
  const finalChunks = trace?.rerank_results.length ?? 0

  return [
    { label: '总耗时', value: formatSeconds(trace?.latency.total_ms ?? 0) },
    { label: 'Retrieval', value: formatSeconds(trace?.latency.retrieval_ms ?? 0) },
    { label: 'LLM', value: formatSeconds(trace?.latency.generation_ms ?? 0) },
    { label: 'Token', value: String(trace?.token_usage.total_tokens ?? 0) },
    { label: '召回', value: String(dense + sparse) },
    { label: '最终', value: String(finalChunks) },
  ]
}

export function TracePanel({ result }: TracePanelProps) {
  const trace = result?.trace
  const summary = getTraceSummary(trace)

  return (
    <aside className="trace-panel" aria-label="RAG Trace 调试面板">
      <div className="trace-panel-header">
        <div>
          <span className="section-label">RAG Trace</span>
          <h3>调用链路</h3>
          <p>按一次问答请求拆解 Query、检索、重排、上下文组装与生成过程。</p>
        </div>
        <span className={`status-badge ${trace ? 'success' : 'neutral'}`}>{trace ? '已生成' : '待提交'}</span>
      </div>

      <div className="trace-summary-grid">
        {summary.map((item) => (
          <article className="trace-summary-tile" key={item.label}>
            <span>{item.label}</span>
            <strong>{item.value}</strong>
          </article>
        ))}
      </div>

      <TraceTimeline trace={trace ?? null} compact />

      <div className="trace-citation-block">
        <div className="panel-title-row compact-row">
          <h3>Citation 引用</h3>
          <span className="panel-tag">{trace?.generation.citations.length ?? result?.citations.length ?? 0} 条</span>
        </div>
        <div className="trace-citation-list">
          {(trace?.generation.citations ?? result?.citations ?? []).map((item) => (
            <article className="trace-citation-card" key={item.chunk_id}>
              <div className="trace-citation-index">C{item.index}</div>
              <div>
                <strong>{item.title || item.source}</strong>
                <small>{item.source}</small>
                <p>{item.snippet || '暂无摘要片段，建议在知识库 Chunk Explorer 中查看原文。'}</p>
                <span>Chunk ID: {item.chunk_id}</span>
              </div>
            </article>
          ))}
          {!(trace?.generation.citations.length ?? result?.citations.length ?? 0) ? (
            <p className="trace-empty-copy">提交问题后，这里会展示答案引用的金融文档片段。</p>
          ) : null}
        </div>
      </div>
    </aside>
  )
}
