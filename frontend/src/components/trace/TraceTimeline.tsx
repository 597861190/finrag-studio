import type { RAGTrace } from '../../lib/api'
import { ContextViewer } from './ContextViewer'
import { LatencyBadge } from './LatencyBadge'
import { RetrievalResultCard } from './RetrievalResultCard'
import { TraceStepCard } from './TraceStepCard'

type TraceTimelineProps = {
  trace?: RAGTrace | null
  compact?: boolean
}

function traceStatus(hasSignal: boolean) {
  return hasSignal ? 'success' : 'neutral'
}

function scoreOf(item: Record<string, unknown>) {
  const value = typeof item.rerank_score === 'number' ? item.rerank_score : item.score
  return typeof value === 'number' ? value.toFixed(4) : '-'
}

function titleOf(item: Record<string, unknown>) {
  const metadata = item.metadata && typeof item.metadata === 'object' ? (item.metadata as Record<string, unknown>) : {}
  return String(item.title ?? metadata.title ?? metadata.source ?? item.source ?? item.chunk_id ?? 'Chunk')
}

function sourceOf(item: Record<string, unknown>) {
  const metadata = item.metadata && typeof item.metadata === 'object' ? (item.metadata as Record<string, unknown>) : {}
  return String(item.source ?? metadata.source ?? '知识库')
}

function modelName(provider: string) {
  return provider === 'mock' || !provider ? 'DeepSeek' : provider
}

export function TraceTimeline({ trace, compact = false }: TraceTimelineProps) {
  if (!trace) {
    return (
      <section className="trace-flow empty">
        <TraceStepCard title="等待提交问题" label="Trace" status="neutral" openByDefault>
          <p className="trace-empty-copy">
            提交问题后，将展示 Query、Query Rewrite、Retriever、Hybrid Retrieval、Rerank、Context Assembly、LLM
            Generation 与 Final Answer 全链路。
          </p>
        </TraceStepCard>
      </section>
    )
  }

  const denseResults = trace.retrieval_results.dense
  const sparseResults = trace.retrieval_results.sparse
  const fusionResults = trace.retrieval_results.fusion
  const rerankResults = trace.rerank_results
  const finalChunks = rerankResults.slice(0, compact ? 3 : 5)
  const recallCount = denseResults.length + sparseResults.length

  return (
    <section className="trace-flow">
      <TraceStepCard
        title="Query"
        label="输入"
        status={traceStatus(Boolean(trace.query.original))}
        metric={<LatencyBadge value={trace.latency.rewrite_ms} />}
        summary="用户原始金融问题与标准化 Query。"
      >
        <div className="trace-kv-grid">
          <div>
            <span>原始 Query</span>
            <strong>{trace.query.original || '-'}</strong>
          </div>
          <div>
            <span>标准化 Query</span>
            <strong>{trace.query.normalized || '-'}</strong>
          </div>
          {trace.query.contextual ? (
            <div>
              <span>会话上下文 Query</span>
              <strong>{trace.query.contextual}</strong>
            </div>
          ) : null}
        </div>
      </TraceStepCard>

      <div className="trace-connector" aria-hidden="true" />

      <TraceStepCard
        title="Query Rewrite"
        label="查询改写"
        status={traceStatus(trace.query.rewrite.length > 0)}
        metric={<LatencyBadge value={trace.latency.rewrite_ms} />}
        summary="将口语化问题改写为更适合金融文档召回的检索表达。"
      >
        <div className="trace-query-rewrite">
          <div>
            <span>原始 Query</span>
            <p>{trace.query.original || '-'}</p>
          </div>
          <div>
            <span>Rewrite Query</span>
            <div className="chip-row">
              {(trace.query.rewrite.length ? trace.query.rewrite : [trace.query.normalized]).map((rewrite) => (
                <span className="chip" key={rewrite}>
                  {rewrite}
                </span>
              ))}
            </div>
          </div>
        </div>
      </TraceStepCard>

      <div className="trace-connector" aria-hidden="true" />

      <TraceStepCard
        title="Retriever"
        label="检索器"
        status={traceStatus(Boolean(trace.runtime.embedding_provider))}
        metric={`${trace.runtime.top_k} Top K`}
        summary="选择知识库、Embedding Provider 与默认检索参数。"
      >
        <div className="trace-kv-grid">
          <div>
            <span>知识库</span>
            <strong>{trace.runtime.knowledge_base_id}</strong>
          </div>
          <div>
            <span>Embedding Provider</span>
            <strong>{trace.runtime.embedding_provider}</strong>
          </div>
          <div>
            <span>检索策略</span>
            <strong>Hybrid Retrieval</strong>
          </div>
        </div>
      </TraceStepCard>

      <div className="trace-connector" aria-hidden="true" />

      <TraceStepCard
        title="Hybrid Retrieval"
        label="混合召回"
        status={traceStatus(fusionResults.length > 0)}
        metric={`${recallCount} 条召回`}
        summary="分别执行 Dense Retrieval 与 Sparse Retrieval，得到语义和关键词两类候选证据。"
      >
        <div className="retrieval-result-grid">
          <RetrievalResultCard title="Dense Retrieval" items={denseResults} scoreLabel="score" />
          <RetrievalResultCard title="Sparse Retrieval" items={sparseResults} scoreLabel="BM25" scoreKey="score" />
        </div>
      </TraceStepCard>

      <div className="trace-connector" aria-hidden="true" />

      <TraceStepCard
        title="Hybrid Fusion"
        label="RRF融合"
        status={traceStatus(fusionResults.length > 0)}
        metric={`Top ${fusionResults.length}`}
        summary="将 Dense 与 Sparse 候选按 RRF 策略融合，形成进入 Rerank 的候选集。"
      >
        <div className="hybrid-fusion-grid">
          <div className="fusion-summary-card">
            <span>融合策略</span>
            <strong>RRF</strong>
          </div>
          <div className="fusion-summary-card">
            <span>输入</span>
            <strong>Dense {denseResults.length} 条 / Sparse {sparseResults.length} 条</strong>
          </div>
          <div className="fusion-summary-card">
            <span>输出</span>
            <strong>Top {fusionResults.length}</strong>
          </div>
        </div>
        <RetrievalResultCard title="融合候选 Top结果" items={fusionResults} scoreLabel="score" />
      </TraceStepCard>

      <div className="trace-connector" aria-hidden="true" />

      <TraceStepCard
        title="Rerank"
        label="重排序"
        status={traceStatus(rerankResults.length > 0)}
        metric={<LatencyBadge value={trace.latency.rerank_ms} />}
        summary="对融合候选 Chunk 进行相关性重排，挑选最终上下文。"
      >
        <div className="hybrid-fusion-grid">
          <div className="fusion-summary-card">
            <span>重排序前</span>
            <strong>{fusionResults.length} chunks</strong>
          </div>
          <div className="fusion-summary-card">
            <span>重排序后</span>
            <strong>{rerankResults.length} chunks</strong>
          </div>
          <div className="fusion-summary-card">
            <span>Reranker</span>
            <strong>{trace.runtime.rerank_provider}</strong>
          </div>
        </div>
        <div className="rerank-list">
          {finalChunks.map((item, index) => (
            <article className="rerank-row" key={`${String(item.chunk_id ?? index)}-${index}`}>
              <div>
                <strong>{titleOf(item)}</strong>
                <span>{sourceOf(item)}</span>
              </div>
              <small>rerank score：{scoreOf(item)}</small>
            </article>
          ))}
        </div>
      </TraceStepCard>

      <div className="trace-connector" aria-hidden="true" />

      <TraceStepCard
        title="Context Assembly"
        label="上下文构建"
        status={traceStatus(Boolean(trace.context.text))}
        metric={`${trace.context.chunk_ids.length} 个 Chunk`}
        summary="将最终 Chunk 拼接为发送给 LLM 的上下文。"
      >
        <ContextViewer text={trace.context.text} chunks={finalChunks} />
      </TraceStepCard>

      <div className="trace-connector" aria-hidden="true" />

      <TraceStepCard
        title="LLM Generation"
        label="生成"
        status={traceStatus(Boolean(trace.generation.answer))}
        metric={<LatencyBadge value={trace.latency.generation_ms} />}
        summary="基于 Context 生成答案，并产出 Citation。"
      >
        <div className="generation-grid">
          <div>
            <span>模型</span>
            <strong>{modelName(trace.runtime.llm_provider)}</strong>
          </div>
          <div>
            <span>Provider</span>
            <strong>{trace.runtime.llm_provider || '-'}</strong>
          </div>
          <div>
            <span>Token</span>
            <strong>{trace.token_usage.total_tokens}</strong>
          </div>
          <div>
            <span>temperature</span>
            <strong>0.1</strong>
          </div>
          <div>
            <span>Citation</span>
            <strong>{trace.generation.citations.length}</strong>
          </div>
        </div>
      </TraceStepCard>

      <div className="trace-connector" aria-hidden="true" />

      <TraceStepCard
        title="Final Answer"
        label="最终回答"
        status={traceStatus(Boolean(trace.generation.answer))}
        metric={`${recallCount} 召回 / ${rerankResults.length} 最终`}
        summary="面向用户展示的金融分析结论。"
      >
        <pre className="answer-text trace-final-answer">{trace.generation.answer || '暂无回答。'}</pre>
      </TraceStepCard>
    </section>
  )
}
