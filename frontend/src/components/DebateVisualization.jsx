import React, { useState, useEffect } from 'react'
import { Card, Timeline, Typography, Tag, Space, Button, Row, Col, Statistic, Divider, Modal, List } from 'antd'
import { ArrowLeftOutlined, ThunderboltOutlined, TrophyOutlined, ExperimentOutlined } from '@ant-design/icons'

const { Title, Text, Paragraph } = Typography

const AGENT_CONFIG = {
  '行情监测员': { icon: '', color: '#1890ff' },
  '技术分析师': { icon: '', color: '#52c41a' },
  '供需分析师': { icon: '', color: '#faad14' },
  '波动率分析师': { icon: '', color: '#f5222d' },
  '策略猎手': { icon: '', color: '#722ed1' },
  '回测工程师': { icon: '', color: '#13c2c2' },
  '风控分析师': { icon: '', color: '#eb2f96' },
  '质疑者': { icon: '', color: '#8c8c8c' },
  '主持人': { icon: '', color: '#666' },
}

const DebateVisualization = ({ report, onBack }) => {
  const [selectedRound, setSelectedRound] = useState(null)

  if (!report) {
    return (
      <div style={{ textAlign: 'center', padding: '100px 0' }}>
        <Title level={3} type="secondary">暂无研究数据</Title>
        <Button onClick={onBack}>返回</Button>
      </div>
    )
  }

  const getSentimentColor = (sentiment) => {
    switch (sentiment) {
      case 'bullish': return '#52c41a'
      case 'bearish': return '#f5222d'
      default: return '#888'
    }
  }

  const getSentimentTag = (sentiment) => {
    switch (sentiment) {
      case 'bullish': return <Tag color="green">多头</Tag>
      case 'bearish': return <Tag color="red">空头</Tag>
      default: return <Tag>中性</Tag>
    }
  }

  const handleRoundClick = (round) => {
    setSelectedRound(round)
  }

  const getRoundItems = () => {
    const rounds = []
    let currentRound = 0
    
    report.debate_rounds?.forEach((item) => {
      if (item.role === 'system') {
        currentRound = item.round_num
        rounds.push({
          color: '#666',
          children: (
            <div>
              <Text type="secondary">{item.content}</Text>
            </div>
          ),
          round: currentRound
        })
      } else {
        const config = AGENT_CONFIG[item.speaker] || { icon: '', color: '#888' }
        rounds.push({
          color: config.color,
          dot: config.icon,
          children: (
            <Card 
              size="small" 
              style={{ 
                background: '#1a1a1a', 
                border: `1px solid ${config.color}40`,
                cursor: 'pointer'
              }}
              onClick={() => handleRoundClick(item)}
              bodyStyle={{ padding: 12 }}
            >
              <Space>
                <span style={{ fontSize: 20 }}>{config.icon}</span>
                <div>
                  <Text strong style={{ color: '#fff' }}>{item.speaker}</Text>
                  {getSentimentTag(item.sentiment)}
                </div>
              </Space>
              <Paragraph 
                ellipsis={{ rows: 2, expandable: false }} 
                style={{ color: '#ccc', margin: '8px 0 0 0', fontSize: 13 }}
              >
                {item.content}
              </Paragraph>
            </Card>
          ),
          round: currentRound
        })
      }
    })
    
    return rounds
  }

  return (
    <div>
      {/* 顶部概览 */}
      <Card 
        style={{ marginBottom: 24 }}
        title={
          <Space>
            <span style={{ fontSize: 24 }}></span>
            <Title level={4} style={{ margin: 0 }}>
              {report.target} 多空辩论研究
            </Title>
            <Tag color={report.final_signal === '做多' ? 'green' : report.final_signal === '做空' ? 'red' : 'default'}>
              {report.final_signal}
            </Tag>
          </Space>
        }
        extra={
          <Space>
            <Statistic 
              title="置信度" 
              value={report.confidence} 
              suffix="%" 
              precision={0}
              valueStyle={{ fontSize: 20, color: '#1890ff' }}
            />
            <Button icon={<ArrowLeftOutlined />} onClick={onBack}>
              返回仪表盘
            </Button>
          </Space>
        }
      >
        <Row gutter={24}>
          <Col span={6}>
            <Statistic title="止损价" value={report.stop_loss} precision={2} />
          </Col>
          <Col span={6}>
            <Statistic title="目标价" value={report.target_price} precision={2} />
          </Col>
          <Col span={6}>
            <Statistic title="持有周期" value={report.holding_period} />
          </Col>
          <Col span={6}>
            <Statistic title="分析周期" value={report.period} />
          </Col>
        </Row>
      </Card>

      {/* 辩论时间线 */}
      <Card title=" Agent 辩论过程" style={{ marginBottom: 24 }}>
        <Timeline items={getRoundItems()} />
      </Card>

      {/* 多空观点汇总 */}
      <Row gutter={24}>
        <Col span={12}>
          <Card 
            title=" 多头逻辑" 
            style={{ height: '100%', border: '1px solid #52c41a40' }}
            headStyle={{ background: '#52c41a20' }}
          >
            <Paragraph style={{ color: '#ccc', whiteSpace: 'pre-wrap' }}>
              {report.bull_case}
            </Paragraph>
          </Card>
        </Col>
        <Col span={12}>
          <Card 
            title=" 空头逻辑" 
            style={{ height: '100%', border: '1px solid #f5222d40' }}
            headStyle={{ background: '#f5222d20' }}
          >
            <Paragraph style={{ color: '#ccc', whiteSpace: 'pre-wrap' }}>
              {report.bear_case}
            </Paragraph>
          </Card>
        </Col>
      </Row>

      {/* 风险提示 */}
      {report.key_risks?.length > 0 && (
        <Card title=" 风险提示" style={{ marginTop: 24 }}>
          <Space wrap>
            {report.key_risks.map((risk, i) => (
              <Tag key={i} color="orange" style={{ fontSize: 13, padding: '4px 12px' }}>
                {risk}
              </Tag>
            ))}
          </Space>
        </Card>
      )}

      {/* 回测结果 */}
      {report.backtest && (
        <Card title=" 回测验证" style={{ marginTop: 24 }}>
          <Row gutter={16}>
            <Col span={4}>
              <Statistic 
                title="总收益率" 
                value={report.backtest.total_return} 
                suffix="%"
                precision={2}
                valueStyle={{ color: report.backtest.total_return > 0 ? '#52c41a' : '#f5222d' }}
              />
            </Col>
            <Col span={4}>
              <Statistic 
                title="夏普比率" 
                value={report.backtest.sharpe_ratio}
                precision={2}
                valueStyle={{ color: report.backtest.sharpe_ratio > 1 ? '#52c41a' : '#f5222d' }}
              />
            </Col>
            <Col span={4}>
              <Statistic 
                title="最大回撤" 
                value={report.backtest.max_drawdown}
                suffix="%"
                precision={2}
                valueStyle={{ color: '#f5222d' }}
              />
            </Col>
            <Col span={4}>
              <Statistic 
                title="胜率" 
                value={report.backtest.win_rate}
                suffix="%"
                precision={1}
              />
            </Col>
            <Col span={4}>
              <Statistic 
                title="盈亏比" 
                value={report.backtest.profit_loss_ratio}
                precision={2}
              />
            </Col>
            <Col span={4}>
              <Statistic 
                title="交易次数" 
                value={report.backtest.total_trades}
              />
            </Col>
          </Row>
        </Card>
      )}

      {/* 风控评估 */}
      {report.risk && (
        <Card title=" 风控评估" style={{ marginTop: 24 }}>
          <Row gutter={16}>
            <Col span={6}>
              <Statistic 
                title="保证金占用" 
                value={report.risk.margin_ratio}
                suffix="%"
                precision={1}
              />
            </Col>
            <Col span={6}>
              <Statistic 
                title="5日VaR" 
                value={report.risk.var_5day}
                suffix="%"
                precision={2}
              />
            </Col>
            <Col span={6}>
              <Statistic 
                title="尾部风险" 
                value={report.risk.tail_risk}
                valueStyle={{ 
                  color: 
                    report.risk.tail_risk === '高' ? '#f5222d' : 
                    report.risk.tail_risk === '中' ? '#faad14' : '#52c41a' 
                }}
              />
            </Col>
            <Col span={6}>
              <Statistic 
                title="流动性风险" 
                value={report.risk.liquidity_risk}
                valueStyle={{ 
                  color: 
                    report.risk.liquidity_risk === '高' ? '#f5222d' : 
                    report.risk.liquidity_risk === '中' ? '#faad14' : '#52c41a' 
                }}
              />
            </Col>
          </Row>
        </Card>
      )}

      {/* 发言详情弹窗 */}
      <Modal
        title={
          selectedRound && (
            <Space>
              <span style={{ fontSize: 20 }}>{AGENT_CONFIG[selectedRound.speaker]?.icon || ''}</span>
              <span>{selectedRound.speaker}</span>
              {getSentimentTag(selectedRound.sentiment)}
            </Space>
          )
        }
        open={!!selectedRound}
        onCancel={() => setSelectedRound(null)}
        footer={null}
        width={700}
      >
        {selectedRound && (
          <div>
            <Text type="secondary" style={{ display: 'block', marginBottom: 16 }}>
              角色：{selectedRound.role}
            </Text>
            <Paragraph style={{ fontSize: 15, lineHeight: 1.8 }}>
              {selectedRound.content}
            </Paragraph>
          </div>
        )}
      </Modal>
    </div>
  )
}

export default DebateVisualization
