import React from 'react'
import { Select, Button, Space, Typography, Card, Tag, Divider, Timeline } from 'antd'

const { Text } = Typography

const AGENTS = [
  { name: '行情监测员', icon: '', color: '#1890ff', role: '监控市场动态' },
  { name: '技术分析师', icon: '', color: '#52c41a', role: 'K线形态分析' },
  { name: '供需分析师', icon: '', color: '#faad14', role: '供需平衡研究' },
  { name: '波动率分析师', icon: '', color: '#f5222d', role: 'HV/IV分析' },
  { name: '策略猎手', icon: '', color: '#722ed1', role: '交易策略建议' },
  { name: '回测工程师', icon: '', color: '#13c2c2', role: '策略历史验证' },
  { name: '风控分析师', icon: '', color: '#eb2f96', role: '风险评估管理' },
  { name: '质疑者', icon: '', color: '#8c8c8c', role: '漏洞发现专家' },
]

const AgentPanel = ({ symbols, selectedSymbol, onSelectSymbol, onAnalyze, onQuickAnalysis, loading }) => {
  return (
    <div style={{ padding: 16 }}>
      <Text strong style={{ color: '#fff', display: 'block', marginBottom: 12 }}>
        研究品种
      </Text>
      
      <Select
        value={selectedSymbol}
        onChange={onSelectSymbol}
        style={{ width: '100%', marginBottom: 24 }}
        size="large"
        showSearch
        placeholder="请选择期货品种"
        filterOption={(input, option) =>
          String(option.children).toLowerCase().includes(input.toLowerCase())
        }
      >
        {symbols.map(s => (
          <Select.Option key={s.code} value={s.name}>
            {s.name} ({s.code})
          </Select.Option>
        ))}
      </Select>

      <Divider style={{ borderColor: '#333' }} />

      <Text strong style={{ color: '#fff', display: 'block', marginBottom: 12 }}>
        研究团队
      </Text>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
        {AGENTS.map(agent => (
          <Card 
            key={agent.name}
            size="small"
            style={{ 
              background: '#252525',
              border: '1px solid #333'
            }}
            bodyStyle={{ padding: '8px 12px' }}
          >
            <Space>
              <span style={{ fontSize: 18 }}>{agent.icon}</span>
              <div>
                <Text style={{ color: '#fff', display: 'block', fontSize: 13 }}>
                  {agent.name}
                </Text>
                <Text type="secondary" style={{ fontSize: 11 }}>
                  {agent.role}
                </Text>
              </div>
            </Space>
          </Card>
        ))}
      </div>

      <Divider style={{ borderColor: '#333' }} />

      <Space direction="vertical" style={{ width: '100%' }} size="middle">
        <Button 
          type="primary" 
          size="large" 
          block
          loading={loading}
          onClick={() => onAnalyze(selectedSymbol, 'SHORT')}
        >
           启动完整研究（短线）
        </Button>
        
        <Button 
          size="large" 
          block
          loading={loading}
          onClick={() => onAnalyze(selectedSymbol, 'MEDIUM')}
        >
           启动完整研究（中线）
        </Button>

        <Button
          size="large"
          block
          loading={loading}
          onClick={() => onQuickAnalysis(selectedSymbol)}
        >
           快速行情分析
        </Button>
      </Space>

      <Divider style={{ borderColor: '#333' }} />

      <Text type="secondary" style={{ fontSize: 11 }}>
         输入品种名称，即可让AI研究团队对指定品种进行多维度分析
      </Text>
    </div>
  )
}

export default AgentPanel
