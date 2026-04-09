"""
质疑者 Agent
专门负责挑毛病，找出策略的漏洞和风险
"""
from models.models import AgentOpinion, BacktestResult, RiskAnalysis


class SkepticAgent:
    """质疑者"""
    
    name = "质疑者"
    role = "扮演空头角色，专门发现策略漏洞和潜在风险"
    
    def analyze(
        self,
        opinions: list[AgentOpinion],
        backtest: BacktestResult = None,
        risk: RiskAnalysis = None
    ) -> AgentOpinion:
        """质疑分析"""
        
        concerns = []
        risks = []
        valid_concerns = 0
        
        # 检查乐观预期
        bullish_count = sum(1 for o in opinions if o.sentiment == "bullish")
        bearish_count = sum(1 for o in opinions if o.sentiment == "bearish")
        
        if bullish_count > bearish_count * 2:
            concerns.append("市场情绪过于乐观，多头信号可能过度聚集")
            valid_concerns += 1
        
        # 检查回撤风险
        if backtest:
            if backtest.max_drawdown < -15:
                concerns.append(f"最大回撤{backtest.max_drawdown:.1f}%，远超风控线")
                valid_concerns += 2
            if backtest.win_rate < 50:
                concerns.append(f"胜率{backtest.win_rate:.0f}%偏低，盈亏比是否能维持存疑")
                valid_concerns += 1
            if backtest.sharpe_ratio < 1.0:
                concerns.append(f"夏普比率{backtest.sharpe_ratio:.2f}，扣除交易成本后能否盈利？")
                valid_concerns += 1
        
        # 检查风险分析
        if risk:
            if risk.tail_risk == "高":
                concerns.append("尾部风险评级为高，黑天鹅事件可能造成重大损失")
                valid_concerns += 2
            if risk.liquidity_risk != "低":
                concerns.append(f"流动性风险{risk.liquidity_risk}，极端行情可能无法平仓")
                valid_concerns += 1
        
        # 检查置信度
        high_confidence = [o for o in opinions if o.confidence > 75]
        if len(high_confidence) > 3:
            concerns.append("多个Agent给出高置信度信号，存在共振风险")
            valid_concerns += 1
        
        # 常规质疑
        concerns.append("历史回测不代表未来实盘表现")
        concerns.append("样本周期是否足够长？是否经历完整周期？")
        concerns.append("交易成本、滑点是否充分考虑？")
        
        # 综合判断
        if valid_concerns >= 3:
            sentiment = "bearish"
            confidence = 70
        elif valid_concerns >= 1:
            sentiment = "neutral"
            confidence = 60
        else:
            sentiment = "bullish"
            confidence = 55
        
        return AgentOpinion(
            agent_name=self.name,
            agent_role=self.role,
            opinion=f"【质疑者】存在{valid_concerns}个有效质疑点。{' '.join(concerns[:3])}",
            sentiment=sentiment,
            confidence=confidence,
            key_reasons=concerns[:3],
            risks_noted=concerns[3:] if len(concerns) > 3 else concerns
        )
