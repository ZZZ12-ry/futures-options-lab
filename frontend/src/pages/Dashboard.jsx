import React from 'react'
import { Row, Col, Card, Statistic, Progress, Typography, Tag, Space, Button, Table } from 'antd'
import ReactECharts from 'echarts-for-react'
import { 
  ArrowUpOutlined, ArrowDownOutlined, 
  ThunderboltOutlined, TrophyOutlined, ExperimentOutlined 
} from '@ant-design/icons'

const { Title, Text } = Typography

const Dashboard = ({ analysisData, currentReport, onViewDebate }) => {
  if (!analysisData && !currentReport) {
    return (
      <div style={{ textAlign: 'center', padding: '100px 0' }}>
        <Title level={2} type="secondary"> 选择品种并启动研究</Title>
        <Text type="secondary">
          在左侧面板选择期货品种，点击「启动完整研究」开始多Agent协作分析
        </Text>
      </div>
    )
  }

  const quote = analysisData?.quote || currentReport?.quote
  const indicators = analysisData?.indicators || currentReport?.technical
  const volatility = analysisData?.volatility || currentReport?.volatility
  const supplyDemand = analysisData?.supply_demand || currentReport?.supply_demand

  const priceChange = quote?.change_pct > 0

  return (
    <div>
      {/* 行情概览 */}
      {quote && (
        <Card 
          title="行情概览" 
          style={{ marginBottom: 24 }}
          extra={<Tag color={priceChange ? 'green' : 'red'}>{quote.exchange}</Tag>}
        >
          <Row gutter={24}>
            <Col span={6}>
              <Statistic 
                title="当前价格" 
                value={quote.price} 
                precision={2}
                prefix={priceChange ? <ArrowUpOutlined /> : <ArrowDownOutlined />}
                valueStyle={{ color: priceChange ? '#52c41a' : '#f5222d' }}
              />
            </Col>
            <Col span={6}>
              <Statistic 
                title="涨跌" 
                value={quote.change} 
                precision={2}
                valueStyle={{ color: priceChange ? '#52c41a' : '#f5222d' }}
              />
            </Col>
            <Col span={6}>
              <Statistic 
                title="涨跌幅" 
                value={quote.change_pct} 
                precision={2}
                suffix="%"
                valueStyle={{ color: priceChange ? '#52c41a' : '#f5222d' }}
              />
            </Col>
            <Col span={6}>
              <Statistic title="持仓量" value={quote.open_interest} precision={0} />
            </Col>
          </Row>
        </Card>
      )}

      {/* 技术指标 */}
      {indicators && (
        <Card title="技术分析" style={{ marginBottom: 24 }}>
          <Row gutter={[16, 16]}>
            <Col span={8}>
              <Card size="small" title="均线系统">
                <Space direction="vertical">
                  <div>MA5: <Text strong>{indicators.ma5?.toFixed(2)}</Text></div>
                  <div>MA10: <Text strong>{indicators.ma10?.toFixed(2)}</Text></div>
                  <div>MA20: <Text strong>{indicators.ma20?.toFixed(2)}</Text></div>
                  <div>MA60: <Text strong>{indicators.ma60?.toFixed(2)}</Text></div>
                </Space>
              </Card>
            </Col>
            <Col span={8}>
              <Card size="small" title="MACD">
                <Space direction="vertical">
                  <div>DIF: <Text strong>{indicators.macd?.toFixed(2)}</Text></div>
                  <div>DEA: <Text strong>{indicators.macd_signal?.toFixed(2)}</Text></div>
                  <div>MACD柱: <Text strong style={{ color: indicators.macd_hist > 0 ? 'green' : 'red' }}>
                    {indicators.macd_hist?.toFixed(2)}
                  </Text></div>
                </Space>
              </Card>
            </Col>
            <Col span={8}>
              <Card size="small" title="随机指标">
                <Space direction="vertical">
                  <div>KDJ-K: <Text strong>{indicators.kdj_k?.toFixed(2)}</Text></div>
                  <div>KDJ-D: <Text strong>{indicators.kdj_d?.toFixed(2)}</Text></div>
                  <div>KDJ-J: <Text strong>{indicators.kdj_j?.toFixed(2)}</Text></div>
                  <div>RSI: <Text strong>{indicators.rsi?.toFixed(2)}</Text></div>
                </Space>
              </Card>
            </Col>
          </Row>
        </Card>
      )}

      {/* 波动率分析 */}
      {volatility && (
        <Card title="波动率分析" style={{ marginBottom: 24 }}>
          <Row gutter={24}>
            <Col span={8}>
              <Card size="small">
                <Statistic 
                  title="历史波动率(20日)" 
                  value={volatility.hv_20} 
                  suffix="%"
                  precision={2}
                />
              </Card>
            </Col>
            <Col span={8}>
              <Card size="small">
                <Statistic 
                  title="隐含波动率" 
                  value={volatility.iv} 
                  suffix="%"
                  precision={2}
                />
              </Card>
            </Col>
            <Col span={8}>
              <Card size="small">
                <Statistic 
                  title="IV Rank" 
                  value={volatility.iv_rank} 
                  suffix="%"
                  precision={0}
                />
              </Card>
            </Col>
          </Row>
        </Card>
      )}

      {/* 供需分析 */}
      {supplyDemand && (
        <Card title="供需分析" style={{ marginBottom: 24 }}>
          <Row gutter={16}>
            <Col span={6}>
              <Text type="secondary">库存水平</Text>
              <div><Tag>{supplyDemand.inventory}</Tag></div>
            </Col>
            <Col span={6}>
              <Text type="secondary">库存趋势</Text>
              <div><Tag color={supplyDemand.inventory_trend === '去库' ? 'green' : 'red'}>
                {supplyDemand.inventory_trend}
              </Tag></div>
            </Col>
            <Col span={6}>
              <Text type="secondary">产能利用率</Text>
              <div><Text strong>{supplyDemand.capacity_utilization}%</Text></div>
            </Col>
            <Col span={6}>
              <Text type="secondary">季节性</Text>
              <div><Text>{supplyDemand.season_factor}</Text></div>
            </Col>
          </Row>
        </Card>
      )}

      {/* 研究报告预览 */}
      {currentReport && (
        <Card 
          title=" 研究结论" 
          extra={
            <Button type="primary" onClick={onViewDebate}>
              查看完整辩论
            </Button>
          }
          style={{ marginBottom: 24 }}
        >
          <Row gutter={24}>
            <Col span={6}>
              <Statistic 
                title="最终信号" 
                value={currentReport.final_signal}
                valueStyle={{ 
                  color: 
                    currentReport.final_signal === '做多' ? '#52c41a' : 
                    currentReport.final_signal === '做空' ? '#f5222d' : '#888'
                }}
              />
            </Col>
            <Col span={6}>
              <Statistic 
                title="置信度" 
                value={currentReport.confidence}
                suffix="%"
                precision={0}
              />
            </Col>
            <Col span={6}>
              <Statistic 
                title="止损价" 
                value={currentReport.stop_loss}
                precision={2}
              />
            </Col>
            <Col span={6}>
              <Statistic 
                title="目标价" 
                value={currentReport.target_price}
                precision={2}
              />
            </Col>
          </Row>
          
          <div style={{ marginTop: 24 }}>
            <Text strong style={{ display: 'block', marginBottom: 8 }}>多头逻辑:</Text>
            <Text type="secondary">{currentReport.bull_case}</Text>
          </div>
          
          <div style={{ marginTop: 16 }}>
            <Text strong style={{ display: 'block', marginBottom: 8 }}>空头逻辑:</Text>
            <Text type="secondary">{currentReport.bear_case}</Text>
          </div>

          {currentReport.key_risks?.length > 0 && (
            <div style={{ marginTop: 16 }}>
              <Text strong style={{ display: 'block', marginBottom: 8 }}>风险提示:</Text>
              <Space>
                {currentReport.key_risks.map((risk, i) => (
                  <Tag key={i} color="orange">{risk}</Tag>
                ))}
              </Space>
            </div>
          )}
        </Card>
      )}

      {/* 快速分析 Opinions */}
      {analysisData?.opinions && (
        <Card title=" Agent 观点汇总">
          <Space direction="vertical" style={{ width: '100%' }}>
            {analysisData.opinions.map((op, i) => (
              <Card key={i} size="small" style={{ background: '#1a1a1a' }}>
                <Space>
                  <Text strong style={{ color: op.sentiment === 'bullish' ? '#52c41a' : op.sentiment === 'bearish' ? '#f5222d' : '#888' }}>
                    [{op.agent_name}]
                  </Text>
                  <Text>{op.opinion}</Text>
                </Space>
              </Card>
            ))}
          </Space>
        </Card>
      )}
    </div>
  )
}

export default Dashboard
