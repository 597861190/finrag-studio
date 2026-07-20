import type { Citation } from '../lib/api'

type ResultCardProps = {
  answer: string
  citations: Citation[]
}

export function ResultCard({ answer, citations }: ResultCardProps) {
  return (
    <section className="panel answer-panel">
      <div className="panel-title-row">
        <h3>回答结果</h3>
        <span className="panel-tag">已关联证据</span>
      </div>
      <pre className="answer-text">{answer || '提交问题后将在这里展示回答。'}</pre>

      <div className="citation-list">
        {citations.map((citation) => (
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
  )
}
