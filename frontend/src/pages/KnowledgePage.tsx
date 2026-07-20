import { useEffect, useState } from 'react'

import { PageHeader } from '../components/PageHeader'
import { api, type KnowledgeBaseSummary, type KnowledgeChunkSummary, type KnowledgeDocumentSummary } from '../lib/api'

function formatEmbeddingStatus(status?: string) {
  if (!status) return '未开始'
  if (status.toLowerCase() === 'completed') return '已完成'
  if (status.toLowerCase() === 'pending') return '待处理'
  return status
}

function getMetadataValue(metadata: Record<string, unknown> | undefined, key: string, fallback = '-') {
  const value = metadata?.[key]
  return value === undefined || value === null || value === '' ? fallback : String(value)
}

export function KnowledgePage() {
  const [knowledgeBases, setKnowledgeBases] = useState<KnowledgeBaseSummary[]>([])
  const [documents, setDocuments] = useState<KnowledgeDocumentSummary[]>([])
  const [chunks, setChunks] = useState<KnowledgeChunkSummary[]>([])
  const [selectedDocumentId, setSelectedDocumentId] = useState<string | null>(null)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [status, setStatus] = useState<string>('等待上传金融文档')
  const [uploading, setUploading] = useState(false)

  async function refreshKnowledge() {
    const result = await api.getKnowledgeBases()
    setKnowledgeBases(result)
    const documentResult = await api.getKnowledgeDocuments('default')
    setDocuments(documentResult)
    const chunkResult = await api.getKnowledgeChunks('default', selectedDocumentId ?? undefined)
    setChunks(chunkResult)
  }

  useEffect(() => {
    void refreshKnowledge()
  }, [selectedDocumentId])

  async function handleUpload() {
    if (!selectedFile) return
    setUploading(true)
    setStatus('正在解析、切片并写入向量索引')
    try {
      const result = await api.uploadKnowledge(selectedFile)
      setStatus(`已完成：${result.file_name}，新增 ${result.chunk_count} 个 Chunk`)
      setSelectedFile(null)
      await refreshKnowledge()
    } catch (error) {
      setStatus(error instanceof Error ? error.message : '上传失败')
    } finally {
      setUploading(false)
    }
  }

  async function handleRebuildIndex() {
    setStatus('已触发向量索引状态刷新')
    await refreshKnowledge()
  }

  const totalDocuments = knowledgeBases.reduce((total, item) => total + item.document_count, 0)
  const totalChunks = knowledgeBases.reduce((total, item) => total + item.chunk_count, 0)
  const selectedDocument = documents.find((document) => document.document_id === selectedDocumentId) ?? documents[0] ?? null
  const embeddingState = knowledgeBases.every((item) => item.embedding_status === 'Completed')
    ? '已完成'
    : knowledgeBases.some((item) => item.embedding_status === 'Completed')
      ? '进行中'
      : '待处理'

  return (
    <div className="page">
      <PageHeader
        breadcrumb="知识库 / 金融知识资产管理"
        title="金融知识资产管理"
        meta={<span className="status-badge neutral">{knowledgeBases.length} 个知识库 · {totalChunks} 个 Chunk</span>}
        actions={
          <button className="secondary-button" type="button" onClick={handleRebuildIndex}>
            重新构建索引
          </button>
        }
      />

      <div className="summary-strip">
        <article className="summary-tile">
          <span>知识库数量</span>
          <strong>{knowledgeBases.length}</strong>
        </article>
        <article className="summary-tile">
          <span>文档数量</span>
          <strong>{totalDocuments}</strong>
        </article>
        <article className="summary-tile">
          <span>Chunk数量</span>
          <strong>{totalChunks}</strong>
        </article>
        <article className="summary-tile">
          <span>向量索引状态</span>
          <strong>{embeddingState}</strong>
        </article>
      </div>

      <section className="panel knowledge-control-panel">
        <div className="panel-title-row">
          <div>
            <h3>知识库概览</h3>
            <p className="panel-note">默认知识库承载面试演示数据，覆盖上传、切片、Embedding 与 Qdrant 索引状态。</p>
          </div>
        </div>
          <div className="knowledge-control-grid">
            <div>
              <div className="panel-title-row compact-row">
                <h3>文档导入</h3>
                <span className="panel-tag">PDF / TXT / MD</span>
              </div>
              <label className="upload-box">
                <input
                  type="file"
                  accept=".pdf,.txt,.md"
                  onChange={(event) => setSelectedFile(event.target.files?.[0] ?? null)}
                />
                <span>{selectedFile ? selectedFile.name : '选择年报、研报、公告或纪要文件导入默认知识库'}</span>
              </label>
              <div className="action-row">
                <button className="primary-button" disabled={!selectedFile || uploading} onClick={handleUpload}>
                  {uploading ? '处理中...' : '开始导入'}
                </button>
                <span className="helper-text">{status}</span>
              </div>
            </div>

            <table className="data-table index-table">
              <thead>
              <tr>
                <th>阶段</th>
                <th>状态</th>
                <th>当前信号</th>
              </tr>
              </thead>
              <tbody>
                <tr>
                  <td>文档接收</td>
                  <td>
                    <span className={`status-badge ${selectedFile ? 'completed' : 'neutral'}`}>
                      {selectedFile ? '已选择' : '待上传'}
                    </span>
                  </td>
                  <td>{selectedFile ? selectedFile.name : '等待选择源文件'}</td>
                </tr>
                <tr>
                  <td>解析与切片</td>
                  <td>
                    <span className={`status-badge ${uploading ? 'running' : 'neutral'}`}>
                      {uploading ? '运行中' : '队列中'}
                    </span>
                  </td>
                  <td>抽取正文、构建 Chunk 并保留 Metadata</td>
                </tr>
                <tr>
                  <td>向量索引</td>
                  <td>
                    <span className={`status-badge ${embeddingState === '已完成' ? 'completed' : 'neutral'}`}>
                      {embeddingState}
                    </span>
                  </td>
                  <td>当前可检索 Chunk：{totalChunks}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section className="panel">
          <div className="panel-title-row">
            <h3>文档管理</h3>
            <span className="panel-tag">{documents.length} 个文档</span>
          </div>
          <table className="data-table">
            <thead>
              <tr>
                <th>文件</th>
                <th>页数</th>
                <th>Chunk数量</th>
                <th>Embedding状态</th>
                <th>更新时间</th>
              </tr>
            </thead>
            <tbody>
              {documents.map((document) => (
                <tr
                  className={selectedDocumentId === document.document_id ? 'selected-row' : ''}
                  key={document.document_id}
                  onClick={() => setSelectedDocumentId(document.document_id)}
                >
                  <td>
                    <strong>{document.title}</strong>
                    <div className="table-detail">{document.source}</div>
                  </td>
                  <td>{document.page_count || '-'}</td>
                  <td>{document.chunk_count}</td>
                  <td>
                    <span className="status-badge completed">{formatEmbeddingStatus(document.embedding_status)}</span>
                  </td>
                  <td>{getMetadataValue(document.metadata, 'date')}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>

      <div className="two-column">
        <section className="panel">
          <div className="panel-title-row">
            <h3>Chunk 查看器</h3>
            <span className="panel-tag">{chunks.length} 个 Chunk</span>
          </div>
          <div className="table-list">
            {chunks.slice(0, 8).map((chunk) => (
              <article className="list-row vertical diagnostics-item" key={chunk.chunk_id}>
                <div className="diagnostics-item-header">
                  <strong>
                    Chunk #{chunk.chunk_index}
                  </strong>
                  <small>{chunk.token_count} Token</small>
                </div>
                <p>{chunk.content}</p>
                <div className="chunk-meta-row">
                  <span>来源文档：{chunk.document_id}</span>
                  <span>页码：{chunk.page || '-'}</span>
                  <span>Token：{chunk.token_count}</span>
                </div>
                <div className="chunk-meta-row">
                  <span>公司：{getMetadataValue(chunk.metadata, 'company')}</span>
                  <span>行业：{getMetadataValue(chunk.metadata, 'industry')}</span>
                  <span>文档类型：{getMetadataValue(chunk.metadata, 'document_type', 'general')}</span>
                </div>
              </article>
            ))}
          </div>
        </section>

        <section className="panel">
          <div className="panel-title-row">
            <h3>Metadata 展示</h3>
            <span className="panel-tag">{selectedDocument?.document_type ?? '文档'}</span>
          </div>
          <div className="definition-list">
            <div>
              <span>公司</span>
              <strong>{getMetadataValue(selectedDocument?.metadata, 'company')}</strong>
            </div>
            <div>
              <span>行业</span>
              <strong>{getMetadataValue(selectedDocument?.metadata, 'industry')}</strong>
            </div>
            <div>
              <span>年份</span>
              <strong>{getMetadataValue(selectedDocument?.metadata, 'date').slice(0, 4) || '-'}</strong>
            </div>
            <div>
              <span>文档类型</span>
              <strong>{selectedDocument?.document_type ?? '-'}</strong>
            </div>
            <div>
              <span>文档ID</span>
              <strong>{selectedDocument?.document_id ?? '-'}</strong>
            </div>
            <div>
              <span>知识库</span>
              <strong>{selectedDocument?.knowledge_base_id ?? 'default'}</strong>
            </div>
            <div>
              <span>来源</span>
              <strong>{selectedDocument?.source ?? '-'}</strong>
            </div>
            <div>
              <span>Embedding</span>
              <strong>{formatEmbeddingStatus(selectedDocument?.embedding_status)}</strong>
            </div>
          </div>
          <pre className="context-box metadata-box">
            {JSON.stringify(selectedDocument?.metadata ?? {}, null, 2)}
          </pre>
        </section>
      </div>
    </div>
  )
}
