import { useMemo, useState } from 'react'
import type { ConversationSummary } from '../../lib/api'

type ConversationListProps = {
  sessions: ConversationSummary[]
  activeSessionId: string | null
  onSelect: (sessionId: string) => void
  onNewSession: () => void
}

function formatTimestamp(timestamp: string) {
  const date = new Date(timestamp)
  if (Number.isNaN(date.getTime())) return timestamp
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

function getBucket(timestamp: string) {
  const now = new Date()
  const date = new Date(timestamp)
  if (Number.isNaN(date.getTime())) return '更早'

  const startOfToday = new Date(now)
  startOfToday.setHours(0, 0, 0, 0)
  const startOfWeek = new Date(startOfToday)
  startOfWeek.setDate(startOfWeek.getDate() - ((startOfWeek.getDay() + 6) % 7))

  if (date >= startOfToday) return '今天'
  if (date >= startOfWeek) return '本周'
  return '更早'
}

export function ConversationList({ sessions, activeSessionId, onSelect, onNewSession }: ConversationListProps) {
  const [search, setSearch] = useState('')

  const groupedSessions = useMemo(() => {
    const keyword = search.trim().toLowerCase()
    const filtered = sessions.filter((session) => session.title.toLowerCase().includes(keyword))

    return filtered.reduce<Record<string, ConversationSummary[]>>((groups, session) => {
      const bucket = getBucket(session.updated_at)
      groups[bucket] = groups[bucket] ?? []
      groups[bucket].push(session)
      return groups
    }, {})
  }, [search, sessions])

  const groupOrder = ['今天', '本周', '更早'] as const

  return (
    <section className="chat-sidebar">
      <div className="chat-sidebar-header">
        <div>
          <span className="section-label">会话历史</span>
          <h3>研究会话</h3>
        </div>
        <p>围绕公司、行业与事件持续追问。</p>
      </div>

      <div className="conversation-tools">
        <input
          aria-label="搜索会话"
          className="conversation-search"
          placeholder="搜索会话"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
        />
        <button className="primary-button full-width" type="button" onClick={onNewSession}>
          新建会话
        </button>
      </div>

      <div className="conversation-group-list">
        {!sessions.length ? <p className="conversation-empty-tip">暂无会话，先创建一个研究会话。</p> : null}
        {sessions.length > 0 && Object.values(groupedSessions).every((items) => items.length === 0) ? (
          <p className="conversation-empty-tip">未找到匹配的会话。</p>
        ) : null}
        {groupOrder.map((group) => {
          const items = groupedSessions[group] ?? []
          if (!items.length) return null

          return (
            <section className="conversation-group" key={group}>
              <div className="conversation-group-header">
                <span>{group}</span>
                <small>{items.length}</small>
              </div>
              <div className="conversation-list">
                {items.map((session) => {
                  const active = activeSessionId === session.conversation_id
                  return (
                    <button
                      key={session.conversation_id}
                      className={`conversation-item${active ? ' active' : ''}`}
                      type="button"
                      onClick={() => onSelect(session.conversation_id)}
                    >
                      <strong>{session.title}</strong>
                      <div>
                        <span>{session.message_count} 条消息</span>
                        <span>{formatTimestamp(session.updated_at)}</span>
                      </div>
                    </button>
                  )
                })}
              </div>
            </section>
          )
        })}
      </div>
    </section>
  )
}
