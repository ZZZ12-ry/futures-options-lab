"""
行情监测员 Agent
负责追踪期货各品种行情、成交量、持仓量变化
"""
from typing import Dict, List
from models.models import FuturesQuote, AgentOpinion


class MarketObserverAgent:
    """行情监测员"""
    
    name = "行情监测员"
    role = "实时监控市场动态，捕捉价格、成交量、持仓量的异常变化"
    
    def analyze(self, quote: FuturesQuote, historical_data: Dict) -> AgentOpinion:
        """分析当前行情状态"""
        
        opinions = []
        risks = []
        sentiment = "neutral"
        confidence = 60.0
        
        # 价格变动分析
        if quote.change_pct > 2:
            opinions.append(f"价格大幅上涨 {quote.change_pct:.2f}%，强势特征明显")
            sentiment = "bullish"
            confidence = 75.0
        elif quote.change_pct < -2:
            opinions.append(f"价格大幅下跌 {quote.change_pct:.2f}%，弱势特征明显")
            sentiment = "bearish"
            confidence = 75.0
        elif quote.change_pct > 0:
            opinions.append(f"价格小幅上涨 {quote.change_pct:.2f}%，偏强整理")
            sentiment = "bullish"
            confidence = 55.0
        else:
            opinions.append(f"价格小幅下跌 {quote.change_pct:.2f}%，偏弱整理")
            sentiment = "bearish"
            confidence = 55.0
        
        # 成交量分析
        if historical_data and 'volume_trend' in historical_data:
            vol_trend = historical_data['volume_trend']
            if vol_trend > 1.2:
                opinions.append(f"成交量放大 {vol_trend:.1f}倍，资金参与度提升")
            elif vol_trend < 0.8:
                opinions.append(f"成交量萎缩，市场观望情绪浓厚")
                risks.append("流动性降低，突破可能失效")
        
        # 持仓量分析
        if quote.open_interest and quote.volume:
            oi_ratio = quote.open_interest / quote.volume if quote.volume > 0 else 0
            if oi_ratio > 5:
                opinions.append("持仓量/成交量比值高，多空分歧大")
                risks.append("持仓量过高可能引发大幅波动")
        
        # 综合判断
        overall = self._summarize(opinions, sentiment)
        
        return AgentOpinion(
            agent_name=self.name,
            agent_role=self.role,
            opinion=overall,
            sentiment=sentiment,
            confidence=confidence,
            key_reasons=opinions,
            risks_noted=risks
        )
    
    def _summarize(self, opinions: List[str], sentiment: str) -> str:
        """生成总结"""
        if not opinions:
            return "行情无明显异常，建议观望"
        
        prefix = "【行情监测】" if sentiment == "bullish" else "【行情监测】" if sentiment == "bearish" else "【行情监测】"
        return prefix + " ".join(opinions)
