// frontend/src/pages/Upload.jsx

import { useState } from 'react'
import axios from 'axios'

const BASE_URL = 'http://127.0.0.1:8000'

const FORMATS = [
  { label: 'Chase Credit Card', value: 'chase_credit', account_id: 1 },
  { label: 'Chase Checking', value: 'chase_checking', account_id: 2 },
  { label: 'Chase Investment', value: 'chase_investment', account_id: 3 },
]

export default function Upload() {
  const [selectedFormat, setSelectedFormat] = useState(FORMATS[0])
  const [file, setFile] = useState(null)
  const [status, setStatus] = useState(null)  // null | 'loading' | 'success' | 'error'
  const [message, setMessage] = useState('')

  const handleUpload = async () => {
    if (!file) {
      setStatus('error')
      setMessage('Please select a file first.')
      return
    }

    const formData = new FormData()
    formData.append('file', file)

    setStatus('loading')
    setMessage('')

    try {
      const res = await axios.post(
        `${BASE_URL}/transactions/upload?bank_format=${selectedFormat.value}&account_id=${selectedFormat.account_id}&user_id=1`,
        formData,
        { headers: { 'Content-Type': 'multipart/form-data' } }
      )
      setStatus('success')
      setMessage(res.data.message)
    } catch (err) {
      setStatus('error')
      setMessage(err.response?.data?.detail || 'Upload failed. Please try again.')
    }
  }

  return (
    <div style={{ maxWidth: '600px', margin: '0 auto', padding: '40px 24px' }}>

      {/* Header */}
      <div style={{ marginBottom: '32px' }}>
        <h1 style={{ margin: 0, fontSize: '24px', fontWeight: '700', color: '#1e293b' }}>
          Upload Transactions
        </h1>
        <p style={{ margin: '4px 0 0 0', color: '#64748b', fontSize: '14px' }}>
          Upload a CSV export from your bank or brokerage
        </p>
      </div>

      {/* Card */}
      <div style={{
        backgroundColor: 'white',
        borderRadius: '12px',
        padding: '32px',
        boxShadow: '0 1px 3px rgba(0,0,0,0.08)'
      }}>

        {/* Format selector */}
        <div style={{ marginBottom: '24px' }}>
          <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', color: '#374151', marginBottom: '8px' }}>
            Account Type
          </label>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {FORMATS.map((format) => (
              <label key={format.value} style={{
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
                padding: '12px 16px',
                borderRadius: '8px',
                border: `2px solid ${selectedFormat.value === format.value ? '#2563eb' : '#e2e8f0'}`,
                backgroundColor: selectedFormat.value === format.value ? '#eff6ff' : 'white',
                cursor: 'pointer',
                transition: 'all 0.15s'
              }}>
                <input
                  type="radio"
                  name="format"
                  value={format.value}
                  checked={selectedFormat.value === format.value}
                  onChange={() => {
                    setSelectedFormat(format)
                    setFile(null)
                    setStatus(null)
                  }}
                  style={{ accentColor: '#2563eb' }}
                />
                <span style={{ fontSize: '14px', fontWeight: '500', color: '#1e293b' }}>
                  {format.label}
                </span>
              </label>
            ))}
          </div>
        </div>

        {/* File picker */}
        <div style={{ marginBottom: '24px' }}>
          <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', color: '#374151', marginBottom: '8px' }}>
            CSV File
          </label>
          <div style={{
            border: '2px dashed #e2e8f0',
            borderRadius: '8px',
            padding: '24px',
            textAlign: 'center',
            backgroundColor: '#f8fafc'
          }}>
            <input
              type="file"
              accept=".csv,.CSV"
              onChange={(e) => {
                setFile(e.target.files[0])
                setStatus(null)
                setMessage('')
              }}
              style={{ display: 'none' }}
              id="file-input"
            />
            <label htmlFor="file-input" style={{ cursor: 'pointer' }}>
              <p style={{ margin: '0 0 8px 0', fontSize: '14px', color: '#64748b' }}>
                {file ? file.name : 'Click to select a CSV file'}
              </p>
              <span style={{
                display: 'inline-block',
                padding: '6px 16px',
                backgroundColor: '#f1f5f9',
                borderRadius: '6px',
                fontSize: '13px',
                color: '#374151',
                fontWeight: '500'
              }}>
                Browse
              </span>
            </label>
          </div>
        </div>

        {/* Upload button */}
        <button
          onClick={handleUpload}
          disabled={status === 'loading'}
          style={{
            width: '100%',
            padding: '12px',
            backgroundColor: status === 'loading' ? '#93c5fd' : '#2563eb',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            fontSize: '15px',
            fontWeight: '600',
            cursor: status === 'loading' ? 'not-allowed' : 'pointer',
          }}
        >
          {status === 'loading' ? 'Uploading...' : 'Upload'}
        </button>

        {/* Status message */}
        {status === 'success' && (
          <div style={{
            marginTop: '16px',
            padding: '12px 16px',
            backgroundColor: '#f0fdf4',
            borderRadius: '8px',
            border: '1px solid #bbf7d0'
          }}>
            <p style={{ margin: 0, fontSize: '14px', color: '#16a34a', fontWeight: '500' }}>
              ✓ {message}
            </p>
          </div>
        )}

        {status === 'error' && (
          <div style={{
            marginTop: '16px',
            padding: '12px 16px',
            backgroundColor: '#fef2f2',
            borderRadius: '8px',
            border: '1px solid #fecaca'
          }}>
            <p style={{ margin: 0, fontSize: '14px', color: '#dc2626', fontWeight: '500' }}>
              ✗ {message}
            </p>
          </div>
        )}
      </div>
    </div>
  )
}