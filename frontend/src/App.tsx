import { Navigate, NavLink, Route, Routes } from 'react-router-dom'

import { AgentPage } from './pages/AgentPage'
import { AppsPage } from './pages/AppsPage'
import { ChatPage } from './pages/ChatPage'
import { DashboardPage } from './pages/DashboardPage'
import { EvaluationPage } from './pages/EvaluationPage'
import { KnowledgePage } from './pages/KnowledgePage'
import { DiagnosticsPage } from './pages/PlaygroundPage'
import { SettingsPage } from './pages/SettingsPage'

const navigation = [
  { to: '/workspace', label: '工作台', icon: '⌂' },
  { to: '/knowledge', label: '知识库', icon: '▣' },
  { to: '/apps', label: 'AI应用', icon: '◈' },
  { to: '/chat', label: '智能问答', icon: '◇' },
  { to: '/lab', label: '检索实验室', icon: '◎' },
  { to: '/evaluation', label: '评估中心', icon: '▤' },
  { to: '/settings', label: '系统配置', icon: '⚙' },
]

export function App() {
  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-badge">FR</span>
          <div>
            <h1>FinRAG Studio</h1>
            <p>金融知识智能分析平台</p>
          </div>
        </div>

        <nav className="nav">
          {navigation.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}
            >
              <span className="nav-icon">{item.icon}</span>
              {item.label}
            </NavLink>
          ))}
        </nav>
      </aside>

      <main className="main">
        <Routes>
          <Route path="/" element={<Navigate to="/workspace" replace />} />
          <Route path="/workspace" element={<DashboardPage />} />
          <Route path="/overview" element={<Navigate to="/workspace" replace />} />
          <Route path="/dashboard" element={<Navigate to="/workspace" replace />} />
          <Route path="/knowledge" element={<KnowledgePage />} />
          <Route path="/apps" element={<AppsPage />} />
          <Route path="/chat" element={<ChatPage />} />
          <Route path="/research" element={<Navigate to="/chat" replace />} />
          <Route path="/analyst" element={<AgentPage />} />
          <Route path="/workflow" element={<Navigate to="/analyst" replace />} />
          <Route path="/agent" element={<Navigate to="/analyst" replace />} />
          <Route path="/lab" element={<DiagnosticsPage />} />
          <Route path="/monitoring" element={<Navigate to="/lab" replace />} />
          <Route path="/diagnostics" element={<Navigate to="/lab" replace />} />
          <Route path="/playground" element={<Navigate to="/lab" replace />} />
          <Route path="/evaluation" element={<EvaluationPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Routes>
      </main>
    </div>
  )
}
