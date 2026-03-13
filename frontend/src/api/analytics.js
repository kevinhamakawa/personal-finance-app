// frontend/src/api/analytics.js

import axios from 'axios'

const BASE_URL = 'http://127.0.0.1:8000'

export const getMonthlySpending = async (userId = 1) => {
  const res = await axios.get(`${BASE_URL}/analytics/spending/monthly?user_id=${userId}`)
  return res.data
}

export const getYearlySpending = async (userId = 1) => {
  const res = await axios.get(`${BASE_URL}/analytics/spending/yearly?user_id=${userId}`)
  return res.data
}

export const getSpendingByCategory = async (userId = 1) => {
  const res = await axios.get(`${BASE_URL}/analytics/spending/by-category?user_id=${userId}`)
  return res.data
}

export const getInvestmentBalance = async (userId = 1) => {
  const res = await axios.get(`${BASE_URL}/analytics/investments/balance?user_id=${userId}`)
  return res.data
}