"""
技术分析师 Agent
负责K线形态、均线系统、突破信号分析
"""
from models.models import TechnicalIndicators, FuturesQuote, AgentOpinion, SignalType


class TechnicalAnalystAgent:
    """技术分析师"""
    
    name = "技术分析师"
    role = "通过技术指标和图表形态判断价格走势"
    
    def analyze(
        self, 
        indicators: TechnicalIndicators, 
        quote: FuturesQuote
    ) -> AgentOpinion:
        """技术分析"""
        
        opinions = []
        risks = []
        bullish_signals = 0
        bearish_signals = 0
        
        # 均线系统分析
        if indicators.ma5 > indicators.ma10 > indicators.ma20:
            opinions.append("均线多头排列，上升趋势良好")
            bullish_signals += 2
        elif indicators.ma5 < indicators.ma10 < indicators.ma20:
            opinions.append("均线空头排列，下降趋势明显")
            bearish_signals += 2
        elif indicators.ma5 > indicators.ma20:
            opinions.append("短期均线上穿长期均线，金叉信号")
            bullish_signals += 1
        elif indicators.ma5 < indicators.ma20:
            opinions.append("短期均线下穿长期均线，死叉信号")
            bearish_signals += 1
        
        # MACD分析
        if indicators.macd > 0 and indicators.macd_signal > 0:
            opinions.append("MACD双线零轴上方，多头格局")
            bullish_signals += 2
        elif indicators.macd < 0 and indicators.macd_signal < 0:
            opinions.append("MACD双线零轴下方，空头格局")
            bearish_signals += 2
        elif indicators.macd_hist > 0:
            opinions.append("MACD柱状图为正，红柱显现")
            bullish_signals += 1
        else:
            opinions.append("MACD柱状图为负，绿柱显现")
            bearish_signals += 1
        
        # KDJ分析
        if indicators.kdj_k > 80 or indicators.kdj_j > 100:
            opinions.append("KDJ进入超买区域，警惕回调风险")
            risks.append("KDJ超买，可能面临调整")
            bearish_signals += 1
        elif indicators.kdj_k < 20 or indicators.kdj_j < 0:
            opinions.append("KDJ进入超卖区域，存在反弹可能")
            bullish_signals += 1
        elif indicators.kdj_k > indicators.kdj_d:
            opinions.append("KDJ金叉，短期偏多")
            bullish_signals += 1
        else:
            opinions.append("KDJ死叉，短期偏空")
            bearish_signals += 1
        
        # RSI分析
        if indicators.rsi > 70:
            opinions.append(f"RSI={indicators.rsi:.1f}，超买区域")
            risks.append("RSI超买，高位震荡风险")
            bearish_signals += 1
        elif indicators.rsi < 30:
            opinions.append(f"RSI={indicators.rsi:.1f}，超卖区域")
            bullish_signals += 1
        elif indicators.rsi > 50:
            opinions.append(f"RSI={indicators.rsi:.1f}，多方占优")
            bullish_signals += 1
        else:
            opinions.append(f"RSI={indicators.rsi:.1f}，空方占优")
            bearish_signals += 1
        
        # Bollinger Bands
        if quote.price > indicators.boll_upper:
            opinions.append("价格突破布林带上轨，注意超买风险")
            risks.append("价格偏离布林上轨，可能回撤")
            bearish_signals += 1
        elif quote.price < indicators.boll_lower:
            opinions.append("价格跌破布林带下轨，关注反弹机会")
            bullish_signals += 1
        
        # 综合判断
        if bullish_signals > bearish_signals + 2:
            sentiment = "bullish"
            confidence = min(70 + bullish_signals * 2, 90)
            summary = f"技术面偏多（多空信号比 {bullish_signals}:{bearish_signals}）"
        elif bearish_signals > bullish_signals + 2:
            sentiment = "bearish"
            confidence = min(70 + bearish_signals * 2, 90)
            summary = f"技术面偏空（多空信号比 {bullish_signals}:{bearish_signals}）"
        else:
            sentiment = "neutral"
            confidence = 50 + (bullish_signals - bearish_signals) * 5
            summary = f"技术面中性（多空信号比 {bullish_signals}:{bearish_signals}）"
        
        return AgentOpinion(
            agent_name=self.name,
            agent_role=self.role,
            opinion=f"【技术分析】{summary}。{'。'.join(opinions[:4])}",
            sentiment=sentiment,
            confidence=float(confidence),
            key_reasons=opinions,
            risks_noted=risks
        )
