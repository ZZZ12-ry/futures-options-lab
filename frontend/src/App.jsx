import React, { useState, useEffect } from 'react'
import { Layout, Typography, ConfigProvider, theme, Spin, message } from 'antd'
import zhCN from 'antd/locale/zh_CN'
import Dashboard from './pages/Dashboard'
import AgentPanel from './components/AgentPanel'
import DebateVisualization from './components/DebateVisualization'
import ReportPanel from './components/ReportPanel'
import { api } from './services/api'

const { Header, Sider, Content } = Layout
const { Title } = Typography

const App = () => {
  const [symbols, setSymbols] = useState([])
  const [selectedSymbol, setSelectedSymbol] = useState('螺纹钢')
  const [analysisData, setAnalysisData] = useState(null)
  const [currentReport, setCurrentReport] = useState(null)
  const [reports, setReports] = useState([])
  const [loading, setLoading] = useState(false)
  const [activeView, setActiveView] = useState('dashboard') // dashboard | agents | debate

  useEffect(() => {
    loadSymbols()
    loadReports()
  }, [])

  const loadSymbols = async () => {
    try {
      const data = await api.getSymbols()
      setSymbols(data.symbols)
      if (data.symbols && data.symbols.length > 0) {
        setSelectedSymbol(data.symbols[0].name)
      }
    } catch (err) {
      console.error('Failed to load symbols:', err)
    }
  }

  const loadReports = async () => {
    try {
      const data = await api.getReports()
      setReports(data.reports || [])
    } catch (err) {
      console.error('Failed to load reports:', err)
    }
  }

  const handleAnalyze = async (symbol, period = 'SHORT') => {
    setLoading(true)
    setActiveView('debate')
    try {
      message.loading({ content: '多Agent研究中...', key: 'analyze' })
      const periodMap = { 'SHORT': '短线', 'MEDIUM': '中线', 'LONG': '长线' }
      const report = await api.analyze(symbol, periodMap[period] || '短线')
      setCurrentReport(report)
      message.success({ content: '分析完成', key: 'analyze' })
      loadReports()
    } catch (err) {
      message.error({ content: err.message || '分析失败', key: 'analyze' })
    } finally {
      setLoading(false)
    }
  }

  const handleQuickAnalysis = async (symbol) => {
    setLoading(true)
    try {
      const data = await api.getQuickAnalysis(symbol)
      setAnalysisData(data)
    } catch (err) {
      message.error(err.message || '获取数据失败')
    } finally {
      setLoading(false)
    }
  }

  return (
    <ConfigProvider
      locale={zhCN}
      theme={{
        algorithm: theme.darkAlgorithm,
        token: {
          colorPrimary: '#1890ff',
          borderRadius: 8,
        },
      }}
    >
      <Layout style={{ minHeight: '100vh', background: '#141414' }}>
        <Header style={{ 
          background: '#1f1f1f', 
          borderBottom: '1px solid #333',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '0 24px'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <Title level={4} style={{ margin: 0, color: '#fff' }}>
               期货期权量化研究团队
            </Title>
          </div>
          <div style={{ color: '#888', fontSize: 14 }}>
            Multi-Agent Quant Research System v1.0
          </div>
        </Header>

        <Layout>
          <Sider 
            width={280} 
            style={{ 
              background: '#1f1f1f', 
              borderRight: '1px solid #333',
              overflow: 'auto'
            }}
          >
            <AgentPanel
              symbols={symbols}
              selectedSymbol={selectedSymbol}
              onSelectSymbol={setSelectedSymbol}
              onAnalyze={handleAnalyze}
              onQuickAnalysis={handleQuickAnalysis}
              loading={loading}
            />
          </Sider>

          <Content style={{ padding: 24, overflow: 'auto' }}>
            <Spin spinning={loading}>
              {activeView === 'dashboard' && (
                <Dashboard
                  analysisData={analysisData}
                  currentReport={currentReport}
                  onViewDebate={() => setActiveView('debate')}
                />
              )}
              {activeView === 'agents' && (
                <ReportPanel 
                  report={currentReport}
                  onBack={() => setActiveView('dashboard')}
                />
              )}
              {activeView === 'debate' && (
                <DebateVisualization
                  report={currentReport}
                  onBack={() => setActiveView('dashboard')}
                />
              )}
            </Spin>
          </Content>
        </Layout>
      </Layout>
    </ConfigProvider>
  )
}

export default App
