# 期货期权 AI 辩论多智能体系统

> **Futures & Options Quant Research Lab**  
> 模拟真实期货期权基金的量化研究团队，通过多 Agent 协作、辩论机制，输出结构化投资建议

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)
![React](https://img.shields.io/badge/React-18+-blue.svg)

---

## 🎯 系统定位

本系统不是简单的行情分析工具，而是**模拟真实期货基金的投研决策流程**：

```
传统期货基金          →    本系统
─────────────────────────────────────────────
行情研究员            →    行情监测员 Market Observer
基本面分析师          →    供需分析师 Supply-Demand Analyst
技术分析顾问          →    技术分析师 Technical Analyst
期权策略师            →    波动率分析师 Volatility Analyst
投资经理 (提策略)      →    策略猎手 Strategy Hunter
回测专员              →    回测工程师 Backtest Engineer
风控总监              →    风控分析师 Risk Analyst
投委会 (挑刺)          →    质疑者 Skeptic
─────────────────────────────────────────────
投资决策              →    多 Agent 辩论 → 最终信号
```

**核心价值**：
- ✅ **避免个人偏见** - 多头/空头对抗，质疑者挑刺
- ✅ **全面覆盖** - 技术面 + 基本面 + 波动率 + 风控
- ✅ **可追溯** - 每笔交易建议都有完整的辩论记录
- ✅ **7×24 小时** - 不间断监控 30+ 期货品种

---

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        仪表盘层 (Frontend)                       │
│   行情概览  │  Agent 辩论可视化  │  期权链  │  仓位追踪  │  研报库  │
└─────────────────────────────────────────────────────────────────┘
                                ↕
┌─────────────────────────────────────────────────────────────────┐
│                       API 网关层 (FastAPI)                       │
│   /symbols  /quote  /analyze  /reports  /indicators  /health    │
└─────────────────────────────────────────────────────────────────┘
                                ↕
┌─────────────────────────────────────────────────────────────────┐
│                    研究团队层 (8 个 AI Agents)                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │ 行情监测员   │  │ 技术分析师   │  │ 供需分析师   │             │
│  │ 实时行情监控 │  │ K 线/指标分析│  │ 库存/产能/宏观│            │
│  └─────────────┘  └─────────────┘  └─────────────┘             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │ 波动率分析师 │  │ 策略猎手     │  │ 回测工程师   │             │
│  │ IV/HV/偏度  │  │ 提出交易策略 │  │ 历史模拟验证 │             │
│  └─────────────┘  └─────────────┘  └─────────────┘             │
│  ┌─────────────┐  ┌─────────────┐                              │
│  │ 风控分析师   │  │ 质疑者       │                              │
│  │ 保证金/VaR  │  │ 检测过拟合/漏洞│                             │
│  └─────────────┘  └─────────────┘                              │
└─────────────────────────────────────────────────────────────────┘
                                ↕
┌─────────────────────────────────────────────────────────────────┐
│                      数据层 (akshare + pandas)                    │
│     期货行情  │  期权数据  │  宏观数据  │  库存数据  │  技术指标   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🤖 8 个 AI Agent 职责

| Agent | 角色 | 核心任务 | 输出 |
|-------|------|---------|------|
| **行情监测员**<br>Market Observer | 市场眼睛 | 追踪 30+ 品种的实时行情、成交量、持仓量变化 | 行情快照 + 异常信号 |
| **技术分析师**<br>Technical Analyst | 图表专家 | K 线形态、均线系统 (MA5/10/20/60)、MACD、KDJ、RSI、BOLL | 技术方向判断 |
| **供需分析师**<br>Supply-Demand Analyst | 基本面专家 | 库存周期、产能利用率、季节性因素、进出口、宏观背景 | 供需方向 + 核心逻辑 |
| **波动率分析师**<br>Volatility Analyst | 期权专家 | HV(10/20/60)、IV、IV Rank、IV Skew、期限结构 | 波动率评估 + 期权策略建议 |
| **策略猎手**<br>Strategy Hunter | 投资经理 | 综合各方信息，提出期货趋势策略或期权波动率策略 | 交易信号 + 入场区间 |
| **回测工程师**<br>Backtest Engineer | 验证专员 | 历史模拟，计算收益率、夏普比率、最大回撤、胜率 | 回测报告 + 策略有效性 |
| **风控分析师**<br>Risk Analyst | 风控总监 | 保证金占用、VaR(1 日/5 日)、极端情况压力测试、流动性风险 | 止损建议 + 仓位管理 |
| **质疑者**<br>Skeptic | 投委会 | 检测过拟合、样本外失效、交易成本侵蚀、被忽视的风险 | 尖锐质疑 + 风险警示 |

---

## 📊 核心功能

### 1. 多 Agent 辩论机制

系统不是简单地汇总观点，而是**模拟真实的投委会辩论**：

```
第一轮：各分析师独立研究，形成初步观点
第二轮：多头分析师 vs 空头分析师对抗辩论
第三轮：质疑者尖锐指出分析漏洞
第四轮：策略猎手综合各方意见，形成最终交易建议
第五轮：风控分析师给出止损和仓位建议
```

**输出示例**：
```json
{
  "target": "螺纹钢",
  "final_signal": "做多",
  "confidence": 75,
  "entry_range": "3650-3680",
  "stop_loss": 3580,
  "target_price": 3850,
  "bull_case": "库存持续去化 + 基建预期 + 技术面突破",
  "bear_case": "地产疲软 + 粗钢限产放松 + 宏观不确定性",
  "key_risks": ["政策风险", "需求证伪", "成本坍塌"],
  "backtest": {
    "strategy_name": "趋势突破策略",
    "annualized_return": 23.5,
    "sharpe_ratio": 1.8,
    "max_drawdown": -12.3,
    "win_rate": 58
  }
}
```

### 2. 支持的期货品种 (30+)

**黑色系**：螺纹钢、热卷、铁矿石、焦煤、焦炭、动力煤、玻璃、纯碱  
**农产品**：豆粕、豆油、棕榈油、玉米、白糖、棉花  
**能化**：橡胶、塑料、PP、PVC、甲醇、乙二醇、沥青、原油  
**有色**：黄金、白银、铜、铝、锌、镍、锡

### 3. API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/` | GET | 系统状态检查 |
| `/symbols` | GET | 获取支持的品种列表 |
| `/quote/{symbol}` | GET | 获取实时行情 |
| `/analyze` | POST | **触发完整的多 Agent 辩论分析** |
| `/analysis/{symbol}` | GET | 快速分析（不含完整辩论） |
| `/indicators/{symbol}` | GET | 获取技术指标 |
| `/reports` | GET | 获取历史研报列表 |
| `/report/{id}` | GET | 获取单个研报详情 |
| `/health` | GET | 健康检查 |

---

## 🚀 快速开始

### 方式一：Docker 一键启动（推荐）

```bash
cd futures-options-lab
docker-compose up
```

访问：
- 📊 **前端界面**: http://localhost:3000
- 🔌 **后端 API**: http://localhost:8000
- 📖 **API 文档**: http://localhost:8000/docs

### 方式二：手动启动

#### 后端

```bash
cd backend

# 创建虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 启动服务
uvicorn main:app --reload --port 8000
```

#### 前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

访问 http://localhost:3000

### 方式三：仅使用后端 API（Python 调用）

```python
from models.models import AnalyzeRequest
from agents.debate_manager import DebateManager

# 初始化
debate_manager = DebateManager()

# 准备请求
request = AnalyzeRequest(
    target="螺纹钢",
    period="SHORT"  # 短线/中线/长线
)

# 运行完整辩论分析
report = debate_manager.run_full_analysis(request)

print(f"信号：{report.final_signal}")
print(f"置信度：{report.confidence}%")
print(f"入场区间：{report.entry_range}")
print(f"止损：{report.stop_loss}")
print(f"目标：{report.target_price}")
print(f"多头逻辑：{report.bull_case}")
print(f"空头逻辑：{report.bear_case}")
print(f"风险点：{report.key_risks}")
```

---

## 📁 项目结构

```
futures-options-lab/
├── backend/
│   ├── main.py                 # FastAPI 入口
│   ├── agents/                 # 8 个 AI Agent
│   │   ├── debate_manager.py   # 辩论协调器 ⭐
│   │   ├── market_observer.py  # 行情监测员
│   │   ├── technical_analyst.py
│   │   ├── supply_demand_analyst.py
│   │   ├── volatility_analyst.py
│   │   ├── strategy_hunter.py
│   │   ├── backtest_engineer.py
│   │   ├── risk_analyst.py
│   │   └── skeptic.py          # 质疑者
│   ├── models/
│   │   └── models.py           # Pydantic 数据模型
│   ├── services/
│   │   ├── data_service.py     # 数据服务 (akshare)
│   │   └── llm_service.py      # LLM 调用服务
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── AgentPanel.jsx         # Agent 辩论面板
│   │   │   ├── DebateVisualization.jsx # 辩论可视化
│   │   │   └── ReportPanel.jsx        # 研报面板
│   │   └── pages/
│   │       └── Dashboard.jsx          # 主界面
│   ├── package.json
│   └── vite.config.js
├── docs/
│   └── 启动指南.md
├── docker-compose.yml
├── Dockerfile
└── README.md
```

---

## 🔬 技术栈

| 层级 | 技术 |
|------|------|
| **后端** | Python 3.10+ / FastAPI 0.100+ / akshare / pandas / Pydantic |
| **前端** | React 18 / Ant Design 5 / ECharts / Vite |
| **数据** | akshare (免费财经数据接口) |
| **LLM** | 支持多模型（通义千问/MiniMax/DeepSeek） |
| **部署** | Docker / Docker Compose |

---

## 📝 API 使用示例

### 1. 获取支持的品种

```bash
curl http://localhost:8000/symbols
```

### 2. 获取实时行情

```bash
curl http://localhost:8000/quote/螺纹钢
```

### 3. 触发完整辩论分析

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "target": "螺纹钢",
    "period": "SHORT",
    "include_options": false
  }'
```

### 4. 获取历史研报

```bash
curl http://localhost:8000/reports?limit=10
```

---

## ⚠️ 注意事项

1. **数据来源**：使用 akshare 免费数据，部分品种可能数据不全或延迟
2. **回测结果**：当前为演示目的，回测结果是模拟生成的，实际使用需接入真实回测引擎
3. **风险提示**：本系统仅供研究参考，**不构成投资建议**。期货交易有风险，入市需谨慎
4. **LLM 依赖**：需要配置 LLM API Key（通义千问/MiniMax/DeepSeek）

---

## 🛣️ 开发路线图

- [ ] 接入真实回测引擎（WonderTrader/Backtrader）
- [ ] 实盘交易接口（CTP/RQData）
- [ ] 期权策略模块（垂直价差/跨式/宽跨式）
- [ ] 实时推送（WebSocket）
- [ ] 移动端适配
- [ ] 多语言支持（English/中文）

---

## 📄 License

MIT License

---

## 👨‍💻 作者

**Coral** - 私募基金从业者

> **理念**：AI 的能力上限就是我的能力上限。用 AI 做到 70%，再和专家合作完善到 100%。

---

*最后更新：2026-04-09*
