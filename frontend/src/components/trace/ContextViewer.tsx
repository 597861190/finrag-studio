type ContextViewerProps = {
  text: string
  chunks: Array<Record<string, unknown>>
}

function chunkValue(item: Record<string, unknown>, key: string, fallback = '-') {
  const value = item[key]
  return value === undefined || value === null || value === '' ? fallback : String(value)
}

export function ContextViewer({ text, chunks }: ContextViewerProps) {
  return (
    <div className="context-viewer">
      <details open className="context-viewer-main">
        <summary>
          <strong>最终发送给 LLM 的上下文</strong>
          <span>{chunks.length} 个 Chunk</span>
        </summary>
        <pre className="context-box compact">{text || '暂无上下文。'}</pre>
      </details>

      <div className="context-chunk-list">
        {chunks.slice(0, 4).map((chunk, index) => (
          <details className="context-chunk-card" key={`${String(chunk.chunk_id ?? index)}-${index}`} open={index < 2}>
            <summary>
              <div>
                <strong>Chunk {index + 1}</strong>
                <span>{chunkValue(chunk, 'title', chunkValue(chunk, 'source', '知识库'))}</span>
              </div>
              <small>{chunkValue(chunk, 'rerank_score', chunkValue(chunk, 'score'))}</small>
            </summary>
            <div className="context-chunk-meta">
              <span>来源：{chunkValue(chunk, 'source')}</span>
              <span>页码：{chunkValue(chunk, 'page')}</span>
              <span>相关度：{chunkValue(chunk, 'rerank_score', chunkValue(chunk, 'score'))}</span>
            </div>
            <p>{chunkValue(chunk, 'content').slice(0, 220)}</p>
          </details>
        ))}
      </div>
    </div>
  )
}
