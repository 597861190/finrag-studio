import type { Citation, RAGTrace } from '../../lib/api'
import { TraceTimeline } from '../trace/TraceTimeline'

type Message = {
  role: string
  content: string
  timestamp: string
}

type MessageThreadProps = {
  messages: Message[]
  trace?: RAGTrace | null
  citations?: Citation[]
}

function formatTimestamp(timestamp: string) {
  const date = new Date(timestamp)
  if (Number.isNaN(date.getTime())) {
    return timestamp
  }
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

function EmptyState() {
  return (
    <section className="chat-thread-state">
      <div className="thread-empty-state">
        <span className="section-label">金融 RAG 助手</span>
        <h3>从一个金融分析任务开始</h3>
        <p>系统会自动检索金融知识库、生成可追溯回答，并在下方展开分析过程。</p>
        <div className="analysis-entry-grid">
          <article>
            <strong>公司经营分析</strong>
            <span>分析贵州茅台2024年经营情况</span>
          </article>
          <article>
            <strong>业绩增长归因</strong>
            <span>宁德时代盈利增长来自哪些因素？</span>
          </article>
          <article>
            <strong>行业竞争格局</strong>
            <span>新能源车行业竞争格局如何变化？</span>
          </article>
          <article>
            <strong>风险与机会</strong>
            <span>主要经营风险和投资机会有哪些？</span>
          </article>
        </div>
      </div>
    </section>
  )
}

function UserMessage({ message }: { message: Message }) {
  return (
    <article className="message-entry user">
      <div className="message-entry-header">
        <span className="message-role">用户问题</span>
        <small>{formatTimestamp(message.timestamp)}</small>
      </div>
      <div className="message-body">
        <p>{message.content}</p>
      </div>
    </article>
  )
}

function AssistantMessage({ message }: { message: Message }) {
  return (
    <article className="message-entry assistant">
      <div className="message-entry-header">
        <span className="message-role">分析结论</span>
        <small>{formatTimestamp(message.timestamp)}</small>
      </div>
      <div className="message-body">
        <p>{message.content}</p>
      </div>
    </article>
  )
}

function CitationBlock({ citations = [] }: { citations?: Citation[] }) {
  if (!citations.length) return null

  return (
    <section className="message-citation-block" aria-label="回答引用来源">
      <div className="message-citation-header">
        <span className="section-label">回答引用</span>
        <strong>{citations.length} 条可追溯引用</strong>
      </div>
      <div className="message-citation-list">
        {citations.map((citation) => (
          <article className="message-citation-card" key={citation.chunk_id}>
            <span>C{citation.index}</span>
            <div>
              <strong>{citation.title || citation.source}</strong>
              <small>{citation.source}</small>
              <p>{citation.snippet}</p>
              <small>Chunk ID: {citation.chunk_id}</small>
            </div>
          </article>
        ))}
      </div>
    </section>
  )
}

function TraceDisclosure({ trace, citations = [] }: { trace: RAGTrace; citations?: Citation[] }) {
  return (
    <details className="answer-trace-disclosure">
      <summary>
        <div>
          <span className="section-label">分析过程 / 检索依据</span>
          <strong>点击展开完整 RAG Trace</strong>
        </div>
        <div className="answer-trace-summary">
          <span>{trace.latency.total_ms ? `${trace.latency.total_ms}ms` : '0ms'}</span>
          <span>{trace.token_usage.total_tokens} token</span>
          <span>{citations.length} 引用</span>
        </div>
      </summary>
      <div className="answer-trace-body">
        <TraceTimeline trace={trace} compact />
        <CitationBlock citations={citations} />
      </div>
    </details>
  )
}

export function MessageThread({ messages, trace, citations = [] }: MessageThreadProps) {
  if (!messages.length) {
    return (
      <section className="chat-thread empty">
        <EmptyState />
      </section>
    )
  }

  return (
    <section className="chat-thread">
      {messages.map((message, index) => (
        message.role === 'user' ? (
          <UserMessage key={`${message.timestamp}-${index}`} message={message} />
        ) : (
          <AssistantMessage key={`${message.timestamp}-${index}`} message={message} />
        )
      ))}
      {trace ? <TraceDisclosure trace={trace} citations={citations} /> : null}
    </section>
  )
}
