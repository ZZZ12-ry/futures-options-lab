"""
波动率分析师 Agent
负责分析历史波动率、隐含波动率、IV Rank、波动率期限结构
"""
from models.models import VolatilityAnalysis, AgentOpinion


class VolatilityAnalystAgent:
    """波动率分析师"""
    
    name = "波动率分析师"
    role = "分析波动率水平、结构、期限特征，为期权策略提供依据"
    
    def analyze(
        self, 
        volatility: VolatilityAnalysis,
        symbol_name: str
    ) -> AgentOpinion:
        """波动率分析"""
        
        opinions = []
        risks = []
        signal = 0  # 正=做空波动率, 负=做多波动率
        
        # IV Rank分析
        if volatility.iv_rank < 20:
            opinions.append(f"IV Rank={volatility.iv_rank:.0f}%（历史低位），做多波动率机会")
            signal -= 2
        elif volatility.iv_rank > 80:
            opinions.append(f"IV Rank={volatility.iv_rank:.0f}%（历史高位），做空波动率机会")
            signal += 2
        elif volatility.iv_rank < 40:
            opinions.append(f"IV Rank={volatility.iv_rank:.0f}%，偏低位运行")
            signal -= 1
        elif volatility.iv_rank > 60:
            opinions.append(f"IV Rank={volatility.iv_rank:.0f}%，偏高运行")
            signal += 1
        
        # IV vs HV 比较
        if volatility.iv < volatility.hv_20 * 0.9:
            opinions.append(f"IV({volatility.iv:.1f}%) < HV({volatility.hv_20:.1f}%)，IV偏低估")
            signal -= 1
        elif volatility.iv > volatility.hv_20 * 1.2:
            opinions.append(f"IV({volatility.iv:.1f}%) > HV({volatility.hv_20:.1f}%)，IV偏高估")
            signal += 1
        
        # 期限结构
        if volatility.term_structure == "normal":
            opinions.append("波动率期限结构正常（近低远高），市场平静")
            signal += 1
        elif volatility.term_structure == "inverted":
            opinions.append("波动率期限结构倒挂（近高远低），市场紧张")
            signal -= 1
        
        # 趋势判断
        if signal < -1:
            sentiment = "bullish"  # 做多波动率
            confidence = min(70 + abs(signal) * 5, 88)
            summary = "建议做多波动率策略（如买入跨式/宽跨式）"
        elif signal > 1:
            sentiment = "bearish"  # 做空波动率
            confidence = min(70 + signal * 5, 88)
            summary = "建议做空波动率策略（如卖出跨式/宽跨式）"
        else:
            sentiment = "neutral"
            confidence = 55
            summary = "波动率无明显方向，等待突破"
        
        return AgentOpinion(
            agent_name=self.name,
            agent_role=self.role,
            opinion=f"【波动率分析】{summary}。{'。'.join(opinions)}",
            sentiment=sentiment,
            confidence=float(confidence),
            key_reasons=opinions,
            risks_noted=risks
        )
