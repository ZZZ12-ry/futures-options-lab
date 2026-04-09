"""
风控分析师 Agent
负责评估交易风险，保证风险在可承受范围内
"""
from models.models import RiskAnalysis, AgentOpinion, FuturesQuote, BacktestResult


class RiskAnalystAgent:
    """风控分析师"""
    
    name = "风控分析师"
    role = "评估交易风险，提供仓位管理和止损建议"
    
    def analyze(
        self,
        quote: FuturesQuote,
        backtest: BacktestResult = None,
        target_price: float = None,
        stop_loss: float = None
    ) -> tuple[AgentOpinion, RiskAnalysis]:
        """风控分析"""
        
        opinions = []
        risks = []
        
        # 计算基础风险指标
        current_price = quote.price
        
        # 保证金估算（期货保证金约10-15%）
        margin_ratio = 12.0  # 假设保证金比例
        
        # VaR估算（基于历史波动率）
        if backtest:
            daily_var = abs(backtest.max_drawdown) / 3  # 简化估算
        else:
            daily_var = 2.0  # 默认2%
        
        var_1day = daily_var
        var_5day = daily_var * 2.236  # 5日VaR（假设独立）
        
        # 极端情况估算（3倍VaR）
        worst_case = var_5day * 3
        
        # 流动性风险评估
        liquidity_risk = "低"
        if quote.volume < 100000:
            liquidity_risk = "中"
            risks.append("成交量偏低，流动性风险")
        if quote.volume < 50000:
            liquidity_risk = "高"
            risks.append("成交量过低，滑点风险大")
        
        # 止损建议
        if stop_loss and current_price:
            risk_pct = abs(current_price - stop_loss) / current_price * 100
            if risk_pct > 5:
                opinions.append(f"止损幅度{risk_pct:.1f}%，偏大")
                risks.append("止损过宽，单笔风险大")
            elif risk_pct < 1:
                opinions.append(f"止损幅度{risk_pct:.1f}%，偏小")
                risks.append("止损过窄，容易被扫出")
            else:
                opinions.append(f"止损幅度{risk_pct:.1f}%，合理")
        
        # 仓位建议
        risk_per_trade = 2.0  # 单笔风险2%
        if stop_loss and current_price:
            risk_amount = abs(current_price - stop_loss)
            suggested_position = risk_per_trade / (risk_amount / current_price * 100) * 100
            opinions.append(f"建议仓位：{min(suggested_position, 30):.0f}%（风险控制2%）")
        
        # 回撤评估
        if backtest:
            if backtest.max_drawdown < -20:
                opinions.append(f"历史最大回撤{backtest.max_drawdown:.1f}%，风险较高")
                risks.append("历史回撤大，极端行情需警惕")
            elif backtest.max_drawdown < -10:
                opinions.append(f"历史最大回撤{backtest.max_drawdown:.1f}%，在承受范围")
            else:
                opinions.append(f"历史最大回撤{backtest.max_drawdown:.1f}%，风险可控")
        
        # 尾部风险
        if var_5day > 8:
            tail_risk = "高"
            risks.append("尾部风险高，黑天鹅事件影响大")
        elif var_5day > 5:
            tail_risk = "中"
        else:
            tail_risk = "低"
        
        # 综合判断
        risk_score = len(risks)
        if risk_score >= 3:
            sentiment = "bearish"
            confidence = 65
        elif risk_score >= 1:
            sentiment = "neutral"
            confidence = 60
        else:
            sentiment = "bullish"
            confidence = 70
        
        risk_analysis = RiskAnalysis(
            margin_ratio=margin_ratio,
            var_1day=var_1day,
            var_5day=var_5day,
            worst_case_loss=worst_case,
            liquidity_risk=liquidity_risk,
            tail_risk=tail_risk
        )
        
        return AgentOpinion(
            agent_name=self.name,
            agent_role=self.role,
            opinion=f"【风控评估】{'。'.join(opinions)}。VaR(5日)={var_5day:.1f}%，尾部风险{tail_risk}级",
            sentiment=sentiment,
            confidence=confidence,
            key_reasons=opinions,
            risks_noted=risks
        ), risk_analysis
