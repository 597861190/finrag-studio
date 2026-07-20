import { useState } from 'react'

import { PageHeader } from '../components/PageHeader'
import { api, type AgentResponse } from '../lib/api'

function formatToolName(toolName: string) {
  if (toolName === 'rag_search') return '知识库检索'
  if (toolName === 'company_query') return '财务数据查询'
  if (toolName === 'financial_analysis') return '金融分析'
  return toolName
}

function formatRoute(route?: string) {
  if (route === 'hybrid') return '混合分析路径'
  if (route === 'sql_only') return '结构化数据路径'
  return '知识检索路径'
}

export function AgentPage() {
  const [question, setQuestion] = useState('')
  const [result, setResult] = useState<AgentResponse | null>(null)
  const [loading, setLoading] = useState(false)

  async function handleRun() {
    setLoading(true)
    try {
      const response = await api.agentChat(question)
      setResult(response)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page">
      <PageHeader
        breadcrumb="AI应用 / 金融分析 Agent"
        title="金融分析 Agent"
        meta={<span className="status-badge neutral">{result?.steps.length ?? 0} 个步骤</span>}
      />

      <section className="panel workflow-command">
        <div className="workflow-command-header">
          <div>
            <span className="section-label">任务输入</span>
            <h3>分析任务</h3>
            <p>提交金融研究任务，查看 Planner 路由、工具调用、证据来源与最终分析结论。</p>
          </div>
          <div className="workspace-status">
            <span className={`status-badge ${loading ? 'running' : 'completed'}`}>{loading ? '运行中' : '就绪'}</span>
            <span className="status-badge neutral">{result?.tool_calls.length ?? 0} 次工具调用</span>
          </div>
        </div>
        <div className="input-row">
          <textarea
            className="question-box"
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="例如：分析宁德时代2024年收入增长原因，并给出证据来源。"
          />
          <button className="primary-button large" disabled={loading || !question.trim()} onClick={handleRun}>
            {loading ? '分析中...' : '运行分析'}
          </button>
        </div>
        <div className="summary-strip workflow-summary-strip">
          <article className="summary-tile">
            <span>路由策略</span>
            <strong>{formatRoute(result?.route)}</strong>
          </article>
          <article className="summary-tile">
            <span>Planner说明</span>
            <strong className="summary-copy">{result?.planner_summary ?? '运行后展示 Planner 路由说明。'}</strong>
          </article>
          <article className="summary-tile">
            <span>执行步骤</span>
            <strong>{result?.steps.length ?? 0}</strong>
          </article>
          <article className="summary-tile">
            <span>证据来源</span>
            <strong>{result?.citations.length ?? 0}</strong>
          </article>
        </div>
      </section>

      <div className="workflow-grid">
        <section className="panel">
          <div className="panel-title-row">
            <h3>执行时间线</h3>
            <span className="panel-tag">{result?.steps.length ?? 0} 个步骤</span>
          </div>
          <div className="timeline">
            {(result?.steps ?? []).map((step, index) => (
              <article className="timeline-item workflow-step" key={`${step.name}-${index}`}>
                <div className="workflow-step-header">
                  <strong>
                    {index + 1}. {step.name}
                  </strong>
                  <span className="status-badge completed">已完成</span>
                </div>
                <p>{step.detail}</p>
              </article>
            ))}
          </div>
        </section>

        <section className="panel">
          <div className="panel-title-row">
            <h3>工具调用</h3>
            <span className="panel-tag">{result?.tool_calls.length ?? 0} 条记录</span>
          </div>
          <div className="table-list">
            {(result?.tool_calls ?? []).map((call, index) => (
              <article className="list-row vertical workflow-tool-card" key={`${call.tool_name}-${index}`}>
                <div className="workflow-step-header">
                  <strong>{formatToolName(call.tool_name)}</strong>
                  <span className="status-badge completed">已完成</span>
                </div>
                <small>输入</small>
                <pre className="context-box compact">{JSON.stringify(call.tool_input, null, 2)}</pre>
                <small>输出</small>
                <pre className="context-box compact">{JSON.stringify(call.tool_output, null, 2)}</pre>
              </article>
            ))}
          </div>
        </section>
      </div>

      <div className="two-column">
        <section className="panel">
          <div className="panel-title-row">
            <h3>Citation 来源</h3>
            <span className="panel-tag">{result?.citations.length ?? 0} 条来源</span>
          </div>
          <div className="citation-list">
            {(result?.citations ?? []).map((citation) => (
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

        <section className="panel answer-panel">
          <div className="panel-title-row">
            <h3>分析结论</h3>
            <span className="panel-tag">已关联证据</span>
          </div>
          <pre className="answer-text">{result?.answer ?? '工作流完成后将在这里展示最终分析结论。'}</pre>
        </section>
      </div>
    </div>
  )
}
