"""
数据模型 - Pydantic 模型定义
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Literal
from datetime import datetime
from enum import Enum


class SignalType(str, Enum):
    """交易信号类型"""
    LONG = "做多"
    SHORT = "做空"
    NEUTRAL = "观望"
    NO_SIGNAL = "无信号"


class AnalysisPeriod(str, Enum):
    """分析周期"""
    SHORT = "短线"      # 1-5天
    MEDIUM = "中线"     # 5-20天
    LONG = "长线"        # 20+天


class FuturesQuote(BaseModel):
    """期货行情数据"""
    symbol: str                    # 合约代码 e.g. "RB2505"
    name: str                      # 品种名称 e.g. "螺纹钢"
    exchange: str                  # 交易所 e.g. "SHFE"
    price: float                   # 当前价格
    change: float                  # 涨跌
    change_pct: float              # 涨跌幅 %
    volume: float                  # 成交量
    open_interest: float           # 持仓量
    position: Optional[float] = None  # 持仓额
    timestamp: datetime = Field(default_factory=datetime.now)


class OptionData(BaseModel):
    """期权数据"""
    underlying: str                # 标的期货
    expiry: str                    # 到期日 e.g. "2024-05-25"
    strike: float                  # 行权价
    call_put: Literal["C", "P"]    # 看涨/看跌
    iv: Optional[float] = None     # 隐含波动率
    delta: Optional[float] = None
    gamma: Optional[float] = None
    theta: Optional[float] = None
    vega: Optional[float] = None
    price: float                  # 权利金


class GreeksPortfolio(BaseModel):
    """期权组合Greeks"""
    underlying: str
    total_delta: float = 0
    total_gamma: float = 0
    total_theta: float = 0
    total_vega: float = 0
    iv_rank: float = 0            # IV百分位 0-100
    iv_skew: float = 0            # IV偏度


class TechnicalIndicators(BaseModel):
    """技术指标"""
    ma5: float                    # 5日均线
    ma10: float                   # 10日均线
    ma20: float                   # 20日均线
    ma60: float                   # 60日均线
    macd: float                   # MACD
    macd_signal: float            # MACD信号线
    macd_hist: float              # MACD柱
    kdj_k: float
    kdj_d: float
    kdj_j: float
    boll_upper: float
    boll_mid: float
    boll_lower: float
    rsi: float                    # RSI指标
    atr: float                    # 平均真实波幅


class SupplyDemandFactors(BaseModel):
    """供需分析因素"""
    inventory: str                # 库存水平 "低/中/高"
    inventory_trend: str          # 库存趋势 "去库/累库/平稳"
    capacity_utilization: float   # 产能利用率 %
    import_export: str            # 进出口情况
    season_factor: str             # 季节性因素
    macro_context: str            # 宏观背景


class VolatilityAnalysis(BaseModel):
    """波动率分析"""
    hv_10: float                  # 10日历史波动率
    hv_20: float                  # 20日历史波动率
    hv_60: float                  # 60日历史波动率
    iv: float                     # 当前隐含波动率
    iv_rank: float                # IV所处历史分位 0-100
    iv_percentile: float          # IV历史百分位
    iv_skew: float                # IV偏度
    term_structure: str            # 波动率期限结构 "normal/inverted/flat"


class StrategySignal(BaseModel):
    """策略信号"""
    strategy_name: str            # 策略名称
    direction: SignalType         # 方向
    entry_price: Optional[float] = None
    stop_loss: Optional[float] = None
    target_price: Optional[float] = None
    confidence: float = Field(ge=0, le=100)  # 置信度 0-100
    holding_period: AnalysisPeriod  # 持有周期
    risk_reward_ratio: Optional[float] = None  # 风险收益比


class BacktestResult(BaseModel):
    """回测结果"""
    strategy_name: str
    total_return: float           # 总收益率 %
    annualized_return: float      # 年化收益率 %
    sharpe_ratio: float            # 夏普比率
    max_drawdown: float           # 最大回撤 %
    win_rate: float               # 胜率 %
    profit_loss_ratio: float      # 盈亏比
    total_trades: int             # 总交易次数
    avg_trade_return: float      # 平均每笔收益 %


class RiskAnalysis(BaseModel):
    """风险分析"""
    margin_ratio: float           # 保证金占用 %
    var_1day: float               # 1日VaR %
    var_5day: float               # 5日VaR %
    worst_case_loss: float         # 极端情况损失 %
    liquidity_risk: str            # 流动性风险 "低/中/高"
    tail_risk: str                 # 尾部风险等级


class DebateRound(BaseModel):
    """辩论轮次"""
    round_num: int
    speaker: str                  # 发言者
    role: str                     # Agent角色
    content: str                  # 发言内容
    sentiment: Literal["bullish", "bearish", "neutral"]  # 情绪倾向
    timestamp: datetime = Field(default_factory=datetime.now)


class AgentOpinion(BaseModel):
    """单个Agent观点"""
    agent_name: str
    agent_role: str
    opinion: str
    sentiment: Literal["bullish", "bearish", "neutral"]
    confidence: float
    key_reasons: List[str]
    risks_noted: List[str]


class ResearchReport(BaseModel):
    """完整研报"""
    id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    target: str                   # 研究对象 e.g. "螺纹钢"
    period: AnalysisPeriod        # 分析周期
    
    # 各维度分析
    technical: Optional[TechnicalIndicators] = None
    supply_demand: Optional[SupplyDemandFactors] = None
    volatility: Optional[VolatilityAnalysis] = None
    
    # Agent观点汇总
    bull_case: str                # 多头逻辑
    bear_case: str                # 空头逻辑
    debate_rounds: List[DebateRound] = []
    
    # 最终结论
    final_signal: SignalType
    confidence: float
    entry_range: Optional[str] = None
    stop_loss: Optional[float] = None
    target_price: Optional[float] = None
    holding_period: Optional[str] = None
    key_risks: List[str]
    hedge_suggestion: Optional[str] = None  # 对冲建议
    
    # 回测支撑
    backtest: Optional[BacktestResult] = None
    risk: Optional[RiskAnalysis] = None
    
    # 原始数据引用
    quote: Optional[FuturesQuote] = None


class AnalyzeRequest(BaseModel):
    """分析请求"""
    target: str                   # e.g. "螺纹钢" 或 "RB2505"
    period: AnalysisPeriod = AnalysisPeriod.SHORT
    include_options: bool = False  # 是否包含期权分析
