// frontend/src/App.jsx

import { useState } from 'react'
import Dashboard from './pages/Dashboard'
import Upload from './pages/Upload'

const NavItem = ({ label, active, onClick }) => (
  <button
    onClick={onClick}
    style={{
      padding: '8px 16px',
      borderRadius: '6px',
      border: 'none',
      cursor: 'pointer',
      fontSize: '14px',
      fontWeight: '500',
      backgroundColor: active ? '#2563eb' : 'transparent',
      color: active ? 'white' : '#64748b',
    }}
  >
    {label}
  </button>
)

function App() {
  const [page, setPage] = useState('dashboard')

  return (
    <div style={{ backgroundColor: '#f8fafc', minHeight: '100vh' }}>

      {/* Navbar */}
      <div style={{
        backgroundColor: 'white',
        borderBottom: '1px solid #e2e8f0',
        padding: '12px 24px',
        display: 'flex',
        alignItems: 'center',
        gap: '8px'
      }}>
        <span style={{ fontWeight: '700', fontSize: '16px', color: '#1e293b', marginRight: '16px' }}>
          💰 Finance App
        </span>
        <NavItem label="Dashboard" active={page === 'dashboard'} onClick={() => setPage('dashboard')} />
        <NavItem label="Upload" active={page === 'upload'} onClick={() => setPage('upload')} />
      </div>

      {/* Page content */}
      {page === 'dashboard' && <Dashboard />}
      {page === 'upload' && <Upload />}

    </div>
  )
}

export default App