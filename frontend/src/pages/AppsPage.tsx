import { Link } from 'react-router-dom'

import { PageHeader } from '../components/PageHeader'

const apps = [
  {
    title: '智能问答',
    route: '/chat',
    description: '面向金融研究问题的多轮 RAG 问答，内置引用、上下文与 Trace 展示。',
    signal: 'RAG 问答',
  },
  {
    title: '金融分析 Agent',
    route: '/analyst',
    description: '通过 LangGraph 编排知识检索、结构化财务查询和最终分析生成。',
    signal: 'LangGraph',
  },
  {
    title: '检索实验室',
    route: '/lab',
    description: '拆解 Query Rewrite、Hybrid Retrieval、Rerank、Context 与生成结果。',
    signal: 'Trace 实验',
  },
  {
    title: '评估中心',
    route: '/evaluation',
    description: '围绕 RAGAS 指标观察忠实度、回答相关性与 Context 质量。',
    signal: 'RAGAS',
  },
]

export function AppsPage() {
  return (
    <div className="page">
      <PageHeader
        breadcrumb="AI应用 / 应用市场"
        title="AI 应用"
        meta={<span className="status-badge neutral">{apps.length} 个应用</span>}
      />

      <div className="apps-grid">
        {apps.map((app) => (
          <article className="app-card" key={app.title}>
            <div className="app-card-header">
              <span className="panel-tag">{app.signal}</span>
              <h3>{app.title}</h3>
            </div>
            <p>{app.description}</p>
            <footer className="app-card-footer">
              <Link className="primary-button" to={app.route}>
                打开应用
              </Link>
            </footer>
          </article>
        ))}
      </div>
    </div>
  )
}
