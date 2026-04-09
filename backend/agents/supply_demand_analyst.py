"""
供需分析师 Agent
负责分析商品供需平衡、库存、产能、季节性等因素
"""
from typing import Dict
from models.models import SupplyDemandFactors, AgentOpinion


class SupplyDemandAnalystAgent:
    """供需分析师"""
    
    name = "供需分析师"
    role = "分析商品供需平衡、库存周期、产能变化、季节性规律"
    
    def analyze(
        self, 
        supply_demand: SupplyDemandFactors,
        inventory_data: Dict,
        macro: Dict,
        symbol_name: str
    ) -> AgentOpinion:
        """供需分析"""
        
        opinions = []
        risks = []
        bullish_signals = 0
        bearish_signals = 0
        
        # 库存分析
        if supply_demand.inventory == "低":
            opinions.append("社会库存处于低位，支撑价格")
            bullish_signals += 2
        elif supply_demand.inventory == "高":
            opinions.append("社会库存偏高，压力较大")
            bearish_signals += 2
        else:
            opinions.append("库存处于正常水平")
        
        # 库存趋势
        if supply_demand.inventory_trend == "去库":
            opinions.append("库存持续下降，供需偏紧")
            bullish_signals += 2
        elif supply_demand.inventory_trend == "累库":
            opinions.append("库存持续累积，供需宽松")
            bearish_signals += 2
        
        # 产能利用率
        if supply_demand.capacity_utilization > 85:
            opinions.append(f"产能利用率高达{supply_demand.capacity_utilization:.0f}%，供需紧张")
            bullish_signals += 2
            risks.append("高产能利用率下价格弹性大")
        elif supply_demand.capacity_utilization < 70:
            opinions.append(f"产能利用率仅{supply_demand.capacity_utilization:.0f}%，供应过剩")
            bearish_signals += 2
        
        # 季节性
        if supply_demand.season_factor:
            opinions.append(f"季节性因素：{supply_demand.season_factor}")
            if "旺季" in supply_demand.season_factor:
                bullish_signals += 1
            elif "淡季" in supply_demand.season_factor:
                bearish_signals += 1
        
        # 宏观背景
        if macro.get("ppi", 0) > 0:
            opinions.append("PPI同比回升，企业补库意愿增强")
            bullish_signals += 1
        elif macro.get("ppi", 0) < -3:
            opinions.append("PPI大幅负增长，工业需求疲软")
            bearish_signals += 2
        
        if macro.get("pmi", 50) > 50:
            opinions.append(f"PMI={macro['pmi']:.1f}，制造业扩张")
            bullish_signals += 1
        else:
            opinions.append(f"PMI={macro['pmi']:.1f}，制造业收缩")
            bearish_signals += 1
        
        # 综合判断
        if bullish_signals > bearish_signals + 2:
            sentiment = "bullish"
            confidence = min(65 + bullish_signals * 3, 85)
        elif bearish_signals > bullish_signals + 2:
            sentiment = "bearish"
            confidence = min(65 + bearish_signals * 3, 85)
        else:
            sentiment = "neutral"
            confidence = 55
        
        summary = f"供需格局{'偏多' if sentiment == 'bullish' else '偏空' if sentiment == 'bearish' else '平衡'}"
        
        return AgentOpinion(
            agent_name=self.name,
            agent_role=self.role,
            opinion=f"【供需分析】{summary}。{'。'.join(opinions[:4])}",
            sentiment=sentiment,
            confidence=float(confidence),
            key_reasons=opinions,
            risks_noted=risks
        )
