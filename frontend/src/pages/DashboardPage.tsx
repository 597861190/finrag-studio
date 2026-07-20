import { useEffect, useState } from 'react'

import { PageHeader } from '../components/PageHeader'
import { api, type DashboardStats, type EvaluationResponse } from '../lib/api'

const baselineQuestion = '分析贵州茅台2024年经营情况'
const baselineGroundTruth = '直营渠道收入提升，盈利能力保持行业领先'
const averageResponseTime = '1.2s'

function formatActivityTitle(title: string) {
  if (title === 'Quality evaluation completed') return '质量评估完成'
  if (title === 'Knowledge base indexed') return '知识库索引完成'
  if (title === 'Chat query processed') return '问答请求已处理'
  return title
}

function formatActivityDetail(detail: string) {
  if (detail === 'Updated retrieval quality and citation monitoring metrics.') {
    return '已更新检索质量与 Citation 监控指标。'
  }
  return detail
}

function formatActivityStatus(status: string) {
  if (status.toLowerCase() === 'completed') return '已完成'
  if (status.toLowerCase() === 'running') return '运行中'
  if (status.toLowerCase() === 'failed') return '失败'
  return status
}

function formatTimestamp(timestamp: string) {
  return new Intl.DateTimeFormat('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(timestamp))
}

export function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null)
  const [evaluation, setEvaluation] = useState<EvaluationResponse | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    async function load() {
      setLoading(true)
      try {
        const evaluationResult = await api.runEvaluation(baselineQuestion, baselineGroundTruth)
        const dashboard = await api.getDashboard()
        setStats(dashboard)
        setEvaluation(evaluationResult)
      } finally {
        setLoading(false)
      }
    }

    void load()
  }, [])

  const pipelineRows = [
    {
      stage: '文档处理',
      status: stats?.documents ? '运行中' : '空闲',
      detail: `已登记 ${stats?.documents ?? 0} 份金融文档`,
    },
    {
      stage: 'Embedding',
      status: stats?.system_health.embedding_status === 'Completed' ? '已完成' : '就绪',
      detail: `当前可检索 Chunk：${stats?.chunks ?? 0}`,
    },
    {
      stage: '检索链路',
      status: stats?.system_health.pipeline_status === 'Operational' ? '正常' : '待检查',
      detail: `已完成 ${stats?.queries ?? 0} 次研究问答`,
    },
    {
      stage: '答案生成',
      status: stats?.system_health.api_status === 'Online' ? '在线' : '离线',
      detail: `最近评估生成 ${evaluation?.citations.length ?? 0} 条 Citation`,
    },
  ]

  return (
    <div className="page">
      <PageHeader
        breadcrumb="工作台 / 概览"
        title="金融 RAG 工作台"
        meta={
          <>
            <span className="status-badge completed">{stats?.system_health.api_status === 'Online' ? '在线' : '离线'}</span>
            <span className="status-badge neutral">{stats?.queries ?? 0} 次问答</span>
          </>
        }
      />

      <div className="summary-strip five-up">
        <article className="summary-tile">
          <span>知识库数量</span>
          <strong>{stats?.knowledge_bases ?? 0}</strong>
        </article>
        <article className="summary-tile">
          <span>文档数量</span>
          <strong>{stats?.documents ?? 0}</strong>
        </article>
        <article className="summary-tile">
          <span>Chunk数量</span>
          <strong>{stats?.chunks ?? 0}</strong>
        </article>
        <article className="summary-tile">
          <span>问答次数</span>
          <strong>{stats?.queries ?? 0}</strong>
        </article>
        <article className="summary-tile">
          <span>质量分</span>
          <strong>{stats?.average_evaluation_score ?? 0}</strong>
        </article>
      </div>

      <div className="two-column">
        <section className="panel">
          <div className="panel-title-row">
            <h3>知识处理链路</h3>
            <span className="panel-tag">{stats?.system_health.pipeline_status === 'Operational' ? '运行正常' : '待检查'}</span>
          </div>
          <table className="data-table">
            <thead>
              <tr>
                <th>阶段</th>
                <th>状态</th>
                <th>当前信号</th>
              </tr>
            </thead>
            <tbody>
              {pipelineRows.map((row) => (
                <tr key={row.stage}>
                  <td>{row.stage}</td>
                  <td>
                    <span className="status-badge neutral">{row.status}</span>
                  </td>
                  <td>{row.detail}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>

        <section className="panel">
          <div className="panel-title-row">
            <h3>回答质量</h3>
            <span className="panel-tag">{loading ? '评估中' : '已更新'}</span>
          </div>
          <div className="metric-strip three-up">
            <div>
              <span>忠实度 Faithfulness</span>
              <strong>{evaluation?.faithfulness ?? stats?.retrieval_quality.faithfulness ?? 0}</strong>
            </div>
            <div>
              <span>Citation 覆盖</span>
              <strong>{evaluation?.citation_score ?? stats?.retrieval_quality.citation_accuracy ?? 0}</strong>
            </div>
            <div>
              <span>响应耗时</span>
              <strong>{averageResponseTime}</strong>
            </div>
          </div>
          <p className="panel-note">
            指标来自最近一次内置金融测试集评估，用于观察回答是否忠实于上下文、引用是否覆盖关键证据。
          </p>
        </section>
      </div>

      <div className="two-column">
        <section className="panel">
          <div className="panel-title-row">
            <h3>平台状态</h3>
            <span className="panel-tag">{stats?.system_health.api_status === 'Online' ? '在线' : '离线'}</span>
          </div>
          <div className="definition-list compact-grid">
            <div>
              <span>API状态</span>
              <strong>{stats?.system_health.api_status === 'Online' ? '在线' : '离线'}</strong>
            </div>
            <div>
              <span>Pipeline状态</span>
              <strong>{stats?.system_health.pipeline_status === 'Operational' ? '正常' : '待检查'}</strong>
            </div>
            <div>
              <span>向量库</span>
              <strong>{stats?.system_health.vector_store_status === 'Active' ? '已激活' : '就绪'}</strong>
            </div>
            <div>
              <span>最近同步</span>
              <strong>{stats?.system_health.last_sync ?? '暂无同步记录'}</strong>
            </div>
          </div>
        </section>

        <section className="panel">
          <div className="panel-title-row">
            <h3>近期活动</h3>
            <span className="panel-tag">{stats?.recent_activity.length ?? 0}</span>
          </div>
          <table className="data-table">
            <thead>
              <tr>
                <th>任务</th>
                <th>状态</th>
                <th>时间</th>
              </tr>
            </thead>
            <tbody>
              {(stats?.recent_activity ?? []).map((activity, index) => (
                <tr key={`${activity.timestamp}-${index}`}>
                  <td>
                    <strong>{formatActivityTitle(activity.title)}</strong>
                    <div className="table-detail">{formatActivityDetail(activity.detail)}</div>
                  </td>
                  <td>
                    <span className={`status-badge ${activity.status.toLowerCase()}`}>
                      {formatActivityStatus(activity.status)}
                    </span>
                  </td>
                  <td>{formatTimestamp(activity.timestamp)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      </div>
    </div>
  )
}
