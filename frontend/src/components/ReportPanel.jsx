import React from 'react'
import { Card, Typography, Tag, Space, Button, Row, Col, Statistic, List } from 'antd'
import { ArrowLeftOutlined } from '@ant-design/icons'

const { Title, Text, Paragraph } = Typography

const ReportPanel = ({ report, onBack }) => {
  if (!report) {
    return (
      <div style={{ textAlign: 'center', padding: '100px 0' }}>
        <Title level={3} type="secondary">暂无报告</Title>
        <Button onClick={onBack}>返回</Button>
      </div>
    )
  }

  return (
    <div>
      <Button 
        icon={<ArrowLeftOutlined />} 
        onClick={onBack}
        style={{ marginBottom: 24 }}
      >
        返回
      </Button>

      <Card 
        title={` ${report.target} 研究报告`}
        extra={
          <Tag color={report.final_signal === '做多' ? 'green' : report.final_signal === '做空' ? 'red' : 'default'}>
            {report.final_signal}
          </Tag>
        }
      >
        <Row gutter={24}>
          <Col span={6}>
            <Statistic title="置信度" value={report.confidence} suffix="%" precision={0} />
          </Col>
          <Col span={6}>
            <Statistic title="止损价" value={report.stop_loss} precision={2} />
          </Col>
          <Col span={6}>
            <Statistic title="目标价" value={report.target_price} precision={2} />
          </Col>
          <Col span={6}>
            <Statistic title="持有周期" value={report.holding_period} />
          </Col>
        </Row>
      </Card>

      <Row gutter={24} style={{ marginTop: 24 }}>
        <Col span={12}>
          <Card title=" 多头逻辑" headStyle={{ background: '#52c41a20' }}>
            <Paragraph>{report.bull_case}</Paragraph>
          </Card>
        </Col>
        <Col span={12}>
          <Card title=" 空头逻辑" headStyle={{ background: '#f5222d20' }}>
            <Paragraph>{report.bear_case}</Paragraph>
          </Card>
        </Col>
      </Row>

      {report.key_risks?.length > 0 && (
        <Card title=" 风险提示" style={{ marginTop: 24 }}>
          <Space wrap>
            {report.key_risks.map((risk, i) => (
              <Tag key={i} color="orange">{risk}</Tag>
            ))}
          </Space>
        </Card>
      )}
    </div>
  )
}

export default ReportPanel
