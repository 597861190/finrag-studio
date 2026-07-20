type RetrievalResultCardProps = {
  title: string
  items: Array<Record<string, unknown>>
  scoreLabel?: string
  scoreKey?: 'score' | 'rerank_score' | 'bm25'
}

function valueOf(item: Record<string, unknown>, key: string, fallback = '-') {
  const metadata = item.metadata && typeof item.metadata === 'object' ? (item.metadata as Record<string, unknown>) : {}
  const value = item[key]
  const metadataValue = metadata[key]
  if (value !== undefined && value !== null && value !== '') return String(value)
  if (metadataValue !== undefined && metadataValue !== null && metadataValue !== '') return String(metadataValue)
  return fallback
}

export function RetrievalResultCard({ title, items, scoreLabel = 'score', scoreKey = 'score' }: RetrievalResultCardProps) {
  return (
    <section className="retrieval-result-card">
      <div className="retrieval-result-card-header">
        <strong>{title}</strong>
        <span>{items.length} 条</span>
      </div>
      <div className="retrieval-result-list">
        {items.slice(0, 3).map((item, index) => (
          <article className="retrieval-result-item" key={`${String(item.chunk_id ?? item.document_id ?? index)}-${index}`}>
            <div className="retrieval-result-item-header">
              <strong>{valueOf(item, 'title', valueOf(item, 'document_title', valueOf(item, 'source', `结果 ${index + 1}`)))}</strong>
              <span>
                {scoreLabel}: {valueOf(item, scoreKey)}
              </span>
            </div>
            <p>{valueOf(item, 'content').slice(0, 180)}</p>
            <div className="retrieval-result-meta">
              <span>来源：{valueOf(item, 'source')}</span>
              <span>页码：{valueOf(item, 'page')}</span>
            </div>
          </article>
        ))}
      </div>
    </section>
  )
}
