import { useEffect, useState } from 'react'

import { PageHeader } from '../components/PageHeader'
import { api, type SettingsResponse } from '../lib/api'

export function SettingsPage() {
  const [settings, setSettings] = useState<SettingsResponse | null>(null)

  useEffect(() => {
    async function load() {
      const response = await api.getSettings()
      setSettings(response)
    }

    void load()
  }, [])

  return (
    <div className="page">
      <PageHeader
        breadcrumb="系统配置 / 平台设置"
        title="系统配置"
        meta={
          <>
            <span className="status-badge neutral">{settings?.environment ?? '加载中'}</span>
            <span className="status-badge neutral">{settings?.llm_provider ?? '-'}</span>
          </>
        }
      />

      <div className="summary-strip">
        <article className="summary-tile">
          <span>Embedding</span>
          <strong>{settings?.embedding_provider ?? '-'}</strong>
        </article>
        <article className="summary-tile">
          <span>LLM</span>
          <strong>{settings?.llm_provider ?? '-'}</strong>
        </article>
        <article className="summary-tile">
          <span>Retrieval Top K</span>
          <strong>{settings?.retrieval_top_k ?? 0}</strong>
        </article>
        <article className="summary-tile">
          <span>Rerank</span>
          <strong>{settings?.rerank_provider ?? '-'}</strong>
        </article>
      </div>

      <div className="settings-grid">
        <section className="panel">
          <div className="panel-title-row">
            <h3>平台配置</h3>
            <span className="panel-tag">{settings?.environment ?? '加载中'}</span>
          </div>
          <div className="definition-list single-column">
            <div>
              <span>应用名称</span>
              <strong>{settings?.app_name ?? '-'}</strong>
            </div>
            <div>
              <span>示例知识库</span>
              <strong>{settings?.sample_kb_enabled ? '已启用' : '未启用'}</strong>
            </div>
            <div>
              <span>Vector Database</span>
              <strong>Qdrant</strong>
            </div>
          </div>
        </section>

        <section className="panel">
          <div className="panel-title-row">
            <h3>模型配置</h3>
            <span className="panel-tag">Provider</span>
          </div>
          <div className="definition-list single-column">
            <div>
              <span>LLM Provider</span>
              <strong>{settings?.llm_provider ?? '-'}</strong>
            </div>
            <div>
              <span>LLM模型</span>
              <strong>{settings?.llm_model ?? '-'}</strong>
            </div>
            <div>
              <span>Embedding Provider</span>
              <strong>{settings?.embedding_provider ?? '-'}</strong>
            </div>
            <div>
              <span>Embedding维度</span>
              <strong>{settings?.embedding_dimension ?? 0}</strong>
            </div>
          </div>
        </section>

        <section className="panel">
          <div className="panel-title-row">
            <h3>RAG默认参数</h3>
            <span className="panel-tag">Runtime</span>
          </div>
          <div className="definition-list single-column">
            <div>
              <span>Retriever</span>
              <strong>Hybrid Retrieval</strong>
            </div>
            <div>
              <span>Retrieval Top K</span>
              <strong>{settings?.retrieval_top_k ?? 0}</strong>
            </div>
            <div>
              <span>Reranker</span>
              <strong>{settings?.rerank_provider ?? '-'}</strong>
            </div>
            <div>
              <span>Rerank Top K</span>
              <strong>{settings?.rerank_top_k ?? 0}</strong>
            </div>
            <div>
              <span>Context最大Chunk数</span>
              <strong>{settings?.context_max_chunks ?? 0}</strong>
            </div>
            <div>
              <span>Context最大字符数</span>
              <strong>{settings?.context_max_chars ?? 0}</strong>
            </div>
          </div>
        </section>
      </div>
    </div>
  )
}
