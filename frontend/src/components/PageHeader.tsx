import type { ReactNode } from 'react'

type PageHeaderProps = {
  breadcrumb: string
  title: string
  meta?: ReactNode
  actions?: ReactNode
}

export function PageHeader({ breadcrumb, title, meta, actions }: PageHeaderProps) {
  return (
    <header className="workspace-header">
      <div className="workspace-header-main">
        <span className="workspace-breadcrumb">{breadcrumb}</span>
        <div className="workspace-title-row">
          <h2>{title}</h2>
          {meta ? <div className="workspace-header-meta">{meta}</div> : null}
        </div>
      </div>
      {actions ? <div className="workspace-header-actions">{actions}</div> : null}
    </header>
  )
}
