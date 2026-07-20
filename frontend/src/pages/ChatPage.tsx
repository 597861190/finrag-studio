import { type ChangeEvent, type FormEvent, useEffect, useRef, useState } from 'react'

import { PageHeader } from '../components/PageHeader'
import { ConversationList } from '../components/chat/ConversationList'
import { MessageThread } from '../components/chat/MessageThread'
import { api, type ChatResponse, type ConversationSummary, type RAGTrace } from '../lib/api'

function createEmptyTrace(sessionId: string): RAGTrace {
  return {
    trace_id: `session-${sessionId}`,
    query: {
      original: '',
      normalized: '',
      rewrite: [],
    },
    retrieval_results: {
      dense: [],
      sparse: [],
      fusion: [],
    },
    rerank_results: [],
    context: {
      text: '',
      chunk_ids: [],
    },
    generation: {
      answer: '',
      citations: [],
    },
    latency: {
      total_ms: 0,
      rewrite_ms: 0,
      retrieval_ms: 0,
      rerank_ms: 0,
      generation_ms: 0,
    },
    token_usage: {
      prompt_tokens: 0,
      completion_tokens: 0,
      total_tokens: 0,
    },
    runtime: {
      embedding_provider: '-',
      llm_provider: '-',
      rerank_provider: '-',
      top_k: 0,
      knowledge_base_id: 'default',
    },
    created_at: new Date().toISOString(),
  }
}

export function ChatPage() {
  const [question, setQuestion] = useState('')
  const [sessions, setSessions] = useState<ConversationSummary[]>([])
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null)
  const [result, setResult] = useState<ChatResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const inputRef = useRef<HTMLTextAreaElement>(null)
  const messageCitations = result?.trace?.generation.citations?.length
    ? result.trace.generation.citations
    : (result?.citations ?? [])

  function resizeInput(element: HTMLTextAreaElement) {
    element.style.height = 'auto'
    element.style.height = `${Math.min(element.scrollHeight, 160)}px`
  }

  function handleQuestionChange(event: ChangeEvent<HTMLTextAreaElement>) {
    setQuestion(event.target.value)
    resizeInput(event.target)
  }

  function handleQuestionInput(event: FormEvent<HTMLTextAreaElement>) {
    resizeInput(event.currentTarget)
  }

  async function refreshSessions() {
    const response = await api.getChatSessions()
    setSessions(response)
  }

  useEffect(() => {
    void refreshSessions()
  }, [])

  useEffect(() => {
    if (!question && inputRef.current) {
      inputRef.current.style.height = ''
    }
  }, [question])

  async function handleSubmit(event?: FormEvent<HTMLFormElement>) {
    event?.preventDefault()
    setLoading(true)
    setError('')
    try {
      const response = await api.chat(question, activeSessionId)
      setResult(response)
      setActiveSessionId(response.session_id)
      setQuestion('')
      await refreshSessions()
    } catch (submissionError) {
      setError(submissionError instanceof Error ? submissionError.message : '请求失败')
    } finally {
      setLoading(false)
    }
  }

  async function handleSelectSession(sessionId: string) {
    setActiveSessionId(sessionId)
    const conversation = await api.getChatSession(sessionId)
    setResult((current) => ({
      session_id: sessionId,
      answer: current?.answer ?? '',
      citations: current?.citations ?? [],
      retrieval_trace: current?.retrieval_trace ?? {
        original_query: '',
        contextual_query: '',
        query_rewrite: [],
        retrieved_documents: [],
        rerank_results: [],
        citations: [],
      },
      retrieval: current?.retrieval ?? {
        query: '',
        rewrites: [],
        chunks: [],
        scores: [],
      },
      trace: current?.trace ?? createEmptyTrace(sessionId),
      history: conversation.messages,
    }))
  }

  function handleNewSession() {
    setActiveSessionId(null)
    setResult(null)
    setQuestion('')
  }

  return (
    <div className="page">
      <PageHeader
        breadcrumb="AI应用 / 智能问答"
        title="企业金融 RAG 助手"
        meta={<span className="status-badge neutral">{sessions.length} 个会话 · {result?.citations.length ?? 0} 条 Citation</span>}
      />

      <div className="chat-layout">
        <ConversationList
          sessions={sessions}
          activeSessionId={activeSessionId}
          onSelect={handleSelectSession}
          onNewSession={handleNewSession}
        />

        <section className="chat-main">
          <MessageThread messages={result?.history ?? []} trace={result?.trace ?? null} citations={messageCitations} />

          <form className="chat-composer" onSubmit={handleSubmit}>
            <div className="chat-input-shell">
              <textarea
                ref={inputRef}
                aria-label="问答输入"
                className="chat-input"
                rows={1}
                value={question}
                onChange={handleQuestionChange}
                onInput={handleQuestionInput}
                placeholder="向 FinRAG 提问，例如：分析贵州茅台2024年经营情况，并说明收入增长原因。"
              />
              <div className="chat-input-toolbar">
                {error ? <p className="error-text">{error}</p> : <span />}
                <button className="primary-button send-button" type="submit" disabled={loading || !question.trim()}>
                  {loading ? '生成中...' : '发送'}
                </button>
              </div>
            </div>
          </form>
        </section>
      </div>
    </div>
  )
}
