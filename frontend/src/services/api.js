import axios from 'axios'

const BASE_URL = '/api'

const client = axios.create({
  baseURL: BASE_URL,
  timeout: 60000,
})

export const api = {
  // 获取支持品种
  getSymbols: async () => {
    const res = await client.get('/symbols')
    return res.data
  },

  // 获取行情
  getQuote: async (symbol) => {
    const res = await client.get(`/quote/${symbol}`)
    return res.data
  },

  // 快速分析
  getQuickAnalysis: async (symbol) => {
    const res = await client.get(`/analysis/${symbol}`)
    return res.data
  },

  // 完整多Agent分析
  analyze: async (symbol, period = 'SHORT') => {
    const res = await client.post('/analyze', {
      target: symbol,
      period: period,
      include_options: false
    })
    return res.data
  },

  // 获取历史研报
  getReports: async (limit = 20) => {
    const res = await client.get('/reports', { params: { limit } })
    return res.data
  },

  // 获取单个研报
  getReport: async (reportId) => {
    const res = await client.get(`/report/${reportId}`)
    return res.data
  },

  // 删除研报
  deleteReport: async (reportId) => {
    const res = await client.delete(`/report/${reportId}`)
    return res.data
  },

  // 获取技术指标
  getIndicators: async (symbol) => {
    const res = await client.get(`/indicators/${symbol}`)
    return res.data
  }
}
