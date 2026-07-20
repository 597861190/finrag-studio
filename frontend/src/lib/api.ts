const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000'

export type Citation = {
  index: number
  chunk_id: string
  document_id: string
  title: string
  source: string
  snippet: string
}

export type ChatResponse = {
  session_id: string
  answer: string
  citations: Citation[]
  history: Array<{
    role: string
    content: string
    timestamp: string
  }>
  retrieval_trace: {
    original_query: string
    contextual_query: string
    query_rewrite: string[]
    retrieved_documents: Array<Record<string, unknown>>
    rerank_results: Array<Record<string, unknown>>
    citations: Citation[]
  }
  retrieval: {
    query: string
    rewrites: string[]
    chunks: Array<Record<string, unknown>>
    scores: number[]
  }
  trace: RAGTrace
}

export type ConversationSummary = {
  conversation_id: string
  title: string
  created_at: string
  updated_at: string
  message_count: number
}

export type ConversationDetail = {
  conversation_id: string
  title: string
  created_at: string
  updated_at: string
  messages: Array<{
    role: string
    content: string
    timestamp: string
  }>
}

export type DiagnosticsResponse = {
  question: string
  normalized_query: string
  query_rewrite: string[]
  dense_results: Array<Record<string, unknown>>
  sparse_results: Array<Record<string, unknown>>
  fusion_results: Array<Record<string, unknown>>
  retrieval_candidates: Array<Record<string, unknown>>
  rerank_results: Array<Record<string, unknown>>
  context_chunks: Array<Record<string, unknown>>
  latency: {
    total_ms: number
    rewrite_ms: number
    retrieval_ms: number
    rerank_ms: number
    generation_ms: number
  }
  context: string
  answer: string
  citations: Citation[]
  trace: RAGTrace
}

export type TraceQuery = {
  original: string
  contextual?: string
  normalized: string
  rewrite: string[]
}

export type TraceRetrievalResults = {
  dense: Array<Record<string, unknown>>
  sparse: Array<Record<string, unknown>>
  fusion: Array<Record<string, unknown>>
}

export type RAGTrace = {
  trace_id: string
  query: TraceQuery
  retrieval_results: TraceRetrievalResults
  rerank_results: Array<Record<string, unknown>>
  context: {
    text: string
    chunk_ids: string[]
  }
  generation: {
    answer: string
    citations: Citation[]
  }
  latency: {
    total_ms: number
    rewrite_ms: number
    retrieval_ms: number
    rerank_ms: number
    generation_ms: number
  }
  token_usage: {
    prompt_tokens: number
    completion_tokens: number
    total_tokens: number
  }
  runtime: {
    embedding_provider: string
    llm_provider: string
    rerank_provider: string
    top_k: number
    knowledge_base_id: string
  }
  created_at: string
}

export type DashboardStats = {
  knowledge_bases: number
  documents: number
  chunks: number
  queries: number
  evaluations: number
  average_evaluation_score: number
  retrieval_quality: {
    recall: number
    mrr: number
    citation_accuracy: number
    faithfulness: number
  }
  system_health: {
    api_status: string
    pipeline_status: string
    embedding_status: string
    vector_store_status: string
    last_sync: string
  }
  recent_activity: Array<{
    title: string
    detail: string
    status: string
    timestamp: string
  }>
}

export type KnowledgeBaseSummary = {
  knowledge_base_id: string
  name: string
  document_count: number
  chunk_count: number
  embedding_status: string
}

export type KnowledgeDocumentSummary = {
  document_id: string
  knowledge_base_id: string
  title: string
  source: string
  document_type: string
  chunk_count: number
  page_count: number
  embedding_status: string
  metadata: Record<string, unknown>
}

export type KnowledgeChunkSummary = {
  chunk_id: string
  document_id: string
  knowledge_base_id: string
  page: number
  chunk_index: number
  content: string
  token_count: number
  embedding_status: string
  metadata: Record<string, unknown>
}

export type EvaluationResponse = {
  question: string
  answer: string
  retrieval_score: number
  mrr: number
  citation_score: number
  answer_relevance: number
  faithfulness: number
  answer_relevancy: number
  context_precision: number
  context_recall: number
  ragas_metrics: Record<string, number>
  experiment: Record<string, unknown>
  trace: RAGTrace
  retrieval_chunks: Array<Record<string, unknown>>
  citations: Citation[]
}

export type EvaluationDataset = {
  dataset_id: string
  name: string
  description: string
  cases: Array<{
    case_id: string
    question: string
    ground_truth: string
    category: string
  }>
}

export type SettingsResponse = {
  app_name: string
  environment: string
  embedding_provider: string
  embedding_dimension: number
  llm_provider: string
  llm_model: string
  rerank_provider: string
  retrieval_top_k: number
  rerank_top_k: number
  context_max_chunks: number
  context_max_chars: number
  sample_kb_enabled: boolean
}

export type AgentResponse = {
  answer: string
  route: string
  planner_summary: string
  analysis_summary: string
  steps: Array<{ name: string; detail: string }>
  tool_calls: Array<{
    tool_name: string
    tool_input: Record<string, unknown>
    tool_output: Record<string, unknown>
  }>
  citations: Citation[]
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, init)
  if (!response.ok) {
    const message = await response.text()
    throw new Error(message || `Request failed: ${response.status}`)
  }
  return response.json() as Promise<T>
}

export const api = {
  getDashboard: () => request<DashboardStats>('/api/dashboard'),
  getSettings: () => request<SettingsResponse>('/api/settings'),
  getKnowledgeBases: () => request<KnowledgeBaseSummary[]>('/api/knowledge'),
  getKnowledgeDocuments: (knowledgeBaseId = 'default') =>
    request<KnowledgeDocumentSummary[]>(`/api/knowledge/${knowledgeBaseId}/documents`),
  getKnowledgeChunks: (knowledgeBaseId = 'default', documentId?: string) =>
    request<KnowledgeChunkSummary[]>(
      documentId
        ? `/api/knowledge/${knowledgeBaseId}/documents/${documentId}/chunks`
        : `/api/knowledge/${knowledgeBaseId}/chunks`,
    ),
  chat: (query: string, sessionId?: string | null) =>
    request<ChatResponse>('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, session_id: sessionId }),
    }),
  getChatSessions: () => request<ConversationSummary[]>('/api/chat/sessions'),
  getChatSession: (sessionId: string) => request<ConversationDetail>(`/api/chat/sessions/${sessionId}`),
  runDiagnostics: (question: string) =>
    request<DiagnosticsResponse>('/api/diagnostics', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question }),
    }),
  uploadKnowledge: (file: File, knowledgeBaseId = 'default') => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('knowledge_base_id', knowledgeBaseId)
    return request<{ status: string; chunk_count: number; document_count: number; file_name: string }>(
      '/api/knowledge/upload',
      {
        method: 'POST',
        body: formData,
      },
    )
  },
  runEvaluation: (question: string, expectedAnswer: string) =>
    request<EvaluationResponse>('/api/evaluation/run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question, expected_answer: expectedAnswer }),
    }),
  getEvaluationDatasets: () => request<EvaluationDataset[]>('/api/evaluation/datasets'),
  agentChat: (question: string) =>
    request<AgentResponse>('/api/agent/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question }),
    }),
}
