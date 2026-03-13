// frontend/src/pages/Dashboard.jsx

import { useState, useEffect } from 'react'
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, BarChart, Bar, Legend
} from 'recharts'
import {
  getMonthlySpending,
  getYearlySpending,
  getSpendingByCategory,
  getInvestmentBalance
} from '../api/analytics'

const formatDollar = (value) => `$${value.toLocaleString()}`

const ChartCard = ({ title, children }) => (
  <div style={{
    backgroundColor: 'white',
    borderRadius: '12px',
    padding: '24px',
    marginBottom: '24px',
    boxShadow: '0 1px 3px rgba(0,0,0,0.08)'
  }}>
    <h2 style={{ margin: '0 0 20px 0', fontSize: '16px', fontWeight: '600', color: '#1e293b' }}>
      {title}
    </h2>
    {children}
  </div>
)

const ToggleButton = ({ label, active, onClick }) => (
  <button
    onClick={onClick}
    style={{
      padding: '6px 14px',
      borderRadius: '6px',
      border: 'none',
      cursor: 'pointer',
      fontSize: '13px',
      fontWeight: '500',
      backgroundColor: active ? '#2563eb' : '#f1f5f9',
      color: active ? 'white' : '#64748b',
      marginRight: '8px'
    }}
  >
    {label}
  </button>
)

export default function Dashboard() {
  const [spendingView, setSpendingView] = useState('monthly')
  const [monthlySpending, setMonthlySpending] = useState([])
  const [yearlySpending, setYearlySpending] = useState([])
  const [categorySpending, setCategorySpending] = useState([])
  const [investmentBalance, setInvestmentBalance] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchAll = async () => {
      try {
        const [monthly, yearly, category, investment] = await Promise.all([
          getMonthlySpending(),
          getYearlySpending(),
          getSpendingByCategory(),
          getInvestmentBalance()
        ])
        setMonthlySpending(monthly)
        setYearlySpending(yearly)
        setCategorySpending(category)
        setInvestmentBalance(investment)
      } catch (err) {
        console.error('Failed to fetch data:', err)
      } finally {
        setLoading(false)
      }
    }
    fetchAll()
  }, [])

  const spendingData = spendingView === 'monthly' ? monthlySpending : yearlySpending

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <p style={{ color: '#64748b', fontSize: '16px' }}>Loading dashboard...</p>
      </div>
    )
  }

  return (
    <div style={{ maxWidth: '1100px', margin: '0 auto', padding: '40px 24px' }}>

      {/* Header */}
      <div style={{ marginBottom: '32px' }}>
        <h1 style={{ margin: 0, fontSize: '24px', fontWeight: '700', color: '#1e293b' }}>
          Personal Finance Dashboard
        </h1>
        <p style={{ margin: '4px 0 0 0', color: '#64748b', fontSize: '14px' }}>
          Your spending and investment overview
        </p>
      </div>

      {/* Summary Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '16px', marginBottom: '24px' }}>
        {[
          {
            label: 'Total Spending (This Month)',
            value: formatDollar(monthlySpending[monthlySpending.length - 1]?.total || 0)
          },
          {
            label: 'Total Spending (This Year)',
            value: formatDollar(yearlySpending[yearlySpending.length - 1]?.total || 0)
          },
          {
            label: 'Top Category',
            value: categorySpending[0]?.category || 'N/A'
          }
        ].map((card, i) => (
          <div key={i} style={{
            backgroundColor: 'white',
            borderRadius: '12px',
            padding: '20px',
            boxShadow: '0 1px 3px rgba(0,0,0,0.08)'
          }}>
            <p style={{ margin: '0 0 8px 0', fontSize: '12px', color: '#64748b', fontWeight: '500' }}>
              {card.label}
            </p>
            <p style={{ margin: 0, fontSize: '22px', fontWeight: '700', color: '#1e293b' }}>
              {card.value}
            </p>
          </div>
        ))}
      </div>

      {/* Spending Chart */}
      <ChartCard title="Spending Over Time">
        <div style={{ marginBottom: '16px' }}>
          <ToggleButton label="Monthly" active={spendingView === 'monthly'} onClick={() => setSpendingView('monthly')} />
          <ToggleButton label="Yearly" active={spendingView === 'yearly'} onClick={() => setSpendingView('yearly')} />
        </div>
        <ResponsiveContainer width="100%" height={280}>
          <LineChart data={spendingData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
            <XAxis dataKey="date" tick={{ fontSize: 12, fill: '#64748b' }} />
            <YAxis tickFormatter={formatDollar} tick={{ fontSize: 12, fill: '#64748b' }} />
            <Tooltip formatter={(value) => formatDollar(value)} />
            <Line
              type="monotone"
              dataKey="total"
              stroke="#2563eb"
              strokeWidth={2.5}
              dot={{ r: 4, fill: '#2563eb' }}
              activeDot={{ r: 6 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </ChartCard>

      {/* Spending by Category */}
      <ChartCard title="Spending by Category">
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={categorySpending}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
            <XAxis dataKey="category" tick={{ fontSize: 11, fill: '#64748b' }} />
            <YAxis tickFormatter={formatDollar} tick={{ fontSize: 12, fill: '#64748b' }} />
            <Tooltip formatter={(value) => formatDollar(value)} />
            <Bar dataKey="total" fill="#2563eb" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>

      {/* Investment Balance */}
      <ChartCard title="Investment Portfolio Balance">
        {investmentBalance.length === 0 ? (
          <p style={{ color: '#64748b', fontSize: '14px' }}>
            No investment balance data available yet.
          </p>
        ) : (
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={investmentBalance}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="date" tick={{ fontSize: 12, fill: '#64748b' }} />
              <YAxis tickFormatter={formatDollar} tick={{ fontSize: 12, fill: '#64748b' }} />
              <Tooltip formatter={(value) => formatDollar(value)} />
              <Line
                type="monotone"
                dataKey="balance"
                stroke="#16a34a"
                strokeWidth={2.5}
                dot={{ r: 4, fill: '#16a34a' }}
                activeDot={{ r: 6 }}
              />
            </LineChart>
          </ResponsiveContainer>
        )}
      </ChartCard>

    </div>
  )
}