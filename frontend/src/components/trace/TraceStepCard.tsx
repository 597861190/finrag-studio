import type { ReactNode } from 'react'

type TraceStepCardProps = {
  title: string
  label: string
  status: 'success' | 'error' | 'running' | 'neutral'
  metric?: ReactNode
  summary?: ReactNode
  openByDefault?: boolean
  children: ReactNode
}

export function TraceStepCard({
  title,
  label,
  status,
  metric,
  summary,
  openByDefault = true,
  children,
}: TraceStepCardProps) {
  return (
    <details className={`trace-step-card status-${status}`} open={openByDefault}>
      <summary className="trace-step-summary">
        <div className="trace-step-summary-main">
          <span className="trace-step-label">{label}</span>
          <strong>{title}</strong>
          {summary ? <div className="trace-step-summary-copy">{summary}</div> : null}
        </div>
        <div className="trace-step-summary-meta">
          {metric ? <span className="trace-step-metric">{metric}</span> : null}
          <span className={`status-badge ${status}`}>{status === 'success' ? '成功' : status === 'running' ? '运行中' : status === 'error' ? '失败' : '待观察'}</span>
        </div>
      </summary>
      <div className="trace-step-body">{children}</div>
    </details>
  )
}
