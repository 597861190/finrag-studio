import type { ReactNode } from 'react'

type TraceStageCardProps = {
  title: string
  label: string
  metric?: string
  children: ReactNode
}

export function TraceStageCard({ title, label, metric, children }: TraceStageCardProps) {
  return (
    <article className="trace-stage-card">
      <header className="trace-stage-header">
        <div>
          <span>{label}</span>
          <strong>{title}</strong>
        </div>
        {metric ? <small>{metric}</small> : null}
      </header>
      <div className="trace-stage-body">{children}</div>
    </article>
  )
}
