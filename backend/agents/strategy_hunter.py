"""
策略猎手 Agent
负责提出具体的交易策略建议
"""
from models.models import (
    AgentOpinion, FuturesQuote, TechnicalIndicators,
    VolatilityAnalysis, SupplyDemandFactors, SignalType, AnalysisPeriod
)


class StrategyHunterAgent:
    """策略猎手"""
    
    name = "策略猎手"
    role = "基于多维度分析，提出具体的交易策略和点位建议"
    
    def analyze(
        self,
        quote: FuturesQuote,
        indicators: TechnicalIndicators,
        volatility: VolatilityAnalysis,
        supply_demand: SupplyDemandFactors,
        period: AnalysisPeriod = AnalysisPeriod.SHORT
    ) -> AgentOpinion:
        """策略建议"""
        
        opinions = []
        risks = []
        bullish_count = 0
        bearish_count = 0
        
        # 趋势判断
        if indicators.ma5 > indicators.ma10 and quote.change_pct > 0:
            bullish_count += 2
        elif indicators.ma5 < indicators.ma10 and quote.change_pct < 0:
            bearish_count += 2
        
        # 突破判断
        if quote.price > indicators.boll_upper:
            bullish_count += 1
            opinions.append("价格突破布林上轨，关注能否有效站稳")
        elif quote.price < indicators.boll_lower:
            bearish_count += 1
            opinions.append("价格跌破布林下轨，注意破位风险")
        
        # MACD动能
        if indicators.macd_hist > 0:
            bullish_count += 1
        elif indicators.macd_hist < 0:
            bearish_count += 1
        
        # 供需背景
        if supply_demand.inventory_trend == "去库":
            bullish_count += 1
        elif supply_demand.inventory_trend == "累库":
            bearish_count += 1
        
        # 波动率辅助
        if volatility and volatility.iv_rank < 30:
            opinions.append("低波动率环境下，突破行情酝酿中")
        elif volatility and volatility.iv_rank > 70:
            opinions.append("高波动率下，趋势行情延续性强")
        
        # 计算交易参数
        atr = indicators.atr
        current_price = quote.price
        
        if bullish_count > bearish_count + 1:
            sentiment = "bullish"
            confidence = min(60 + bullish_count * 5, 82)
            
            entry = current_price
            stop_loss = current_price - 2 * atr
            target = current_price + 3 * atr
            
            strategy = f"做多策略：现价{entry:.0f}介入，止损{stop_loss:.0f}，目标{target:.0f}"
            
        elif bearish_count > bullish_count + 1:
            sentiment = "bearish"
            confidence = min(60 + bearish_count * 5, 82)
            
            entry = current_price
            stop_loss = current_price + 2 * atr
            target = current_price - 3 * atr
            
            strategy = f"做空策略：现价{entry:.0f}介入，止损{stop_loss:.0f}，目标{target:.0f}"
            
        else:
            sentiment = "neutral"
            confidence = 50
            strategy = "当前信号不明确，建议等待更清晰的方向"
        
        opinions.append(strategy)
        
        # 风险提示
        if indicators.kdj_k > 85:
            risks.append("KDJ超买，高位追多风险大")
        if indicators.kdj_k < 15:
            risks.append("KDJ超卖，低位追空风险大")
        
        return AgentOpinion(
            agent_name=self.name,
            agent_role=self.role,
            opinion=f"【策略猎手】{' '.join(opinions)}",
            sentiment=sentiment,
            confidence=float(confidence),
            key_reasons=opinions,
            risks_noted=risks
        )
