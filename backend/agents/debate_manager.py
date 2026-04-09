"""
辩论协调器 - 驱动多Agent协作辩论（LLM版本，并行优化）
"""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List
from datetime import datetime
from models.models import (
    ResearchReport, AnalyzeRequest, AgentOpinion,
    DebateRound, SignalType, AnalysisPeriod
)
from services.data_service import data_service
from services.llm_service import llm_service
from agents.llm_agents import AGENT_PROMPTS, build_context_message


def run_sync(coro):
    """在同步上下文中运行协程"""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


class DebateManager:
    """辩论协调器 - LLM驱动，并行优化"""
    
    def __init__(self):
        pass
    
    def run_full_analysis(self, request: AnalyzeRequest) -> ResearchReport:
        """运行完整的多Agent分析"""
        
        # 获取数据
        data = data_service.get_all_analysis(request.target)
        
        if not data.get("quote") or data["quote"].price == 0:
            raise ValueError(f"无法获取 {request.target} 的行情数据")
        
        # 并行生成所有Agent观点
        context = build_context_message(data)
        
        tasks = {
            "market": "分析当前行情，重点关注成交量、持仓量、价格走势的异常信号，给出明确的盘面判断。100字以内。",
            "technical": "从技术面分析，MA、MACD、KDJ、RSI、BOLL等指标综合来看，给出技术方向判断。100字以内。",
            "supply_demand": "从供需面分析，库存周期、产能、季节性、宏观背景，给出方向判断和核心逻辑。100字以内。",
            "bull": "你是一个坚定的多头分析师。从当前市场数据中找出做多的核心逻辑和驱动因素，给出做多的具体理由。150字以内。",
            "bear": "你是一个经验丰富的空头分析师。从当前市场数据中找出做空的核心逻辑和风险因素，给出做空的具体理由。150字以内。",
            "risk": "作为风控专家，识别这笔交易的核心风险，给出止损建议和仓位管理方案。100字以内。",
            "skeptic": "作为质疑者，尖锐地指出上述分析的最大漏洞和被忽视的风险。100字以内。",
        }
        
        # 并行调用LLM
        results = {}
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = {
                key: executor.submit(
                    self._call_llm_sync, key, context, task
                )
                for key, task in tasks.items()
            }
            for key, future in futures.items():
                try:
                    results[key] = future.result(timeout=30)
                except Exception as e:
                    results[key] = f"[错误] {str(e)}"
        
        # 构建辩论轮次
        debate_rounds = []
        
        # 主持人开场
        debate_rounds.append(DebateRound(
            round_num=1, speaker="主持人", role="system",
            content="[第一轮] 各分析师独立研究，形成初步观点",
            sentiment="neutral"
        ))
        
        # 各Agent发言
        round_num = 2
        for agent_key, opinion in results.items():
            if not opinion or opinion.startswith("[错误]"):
                continue
            config = AGENT_PROMPTS.get(agent_key, {})
            name = config.get("name", agent_key)
            
            sentiment = "neutral"
            if any(w in opinion for w in ["做多", "上涨", "多头", "买入", "看多"]):
                sentiment = "bullish"
            elif any(w in opinion for w in ["做空", "下跌", "空头", "卖出", "看空"]):
                sentiment = "bearish"
            
            debate_rounds.append(DebateRound(
                round_num=round_num,
                speaker=name,
                role=config.get("role", ""),
                content=opinion,
                sentiment=sentiment
            ))
            round_num += 1
        
        # 主持人总结
        debate_rounds.append(DebateRound(
            round_num=round_num, speaker="主持人", role="system",
            content="[汇总] 综合各方观点，形成最终结论",
            sentiment="neutral"
        ))
        
        # 汇总结论
        final_signal, confidence = self._aggregate(results)
        quote = data.get("quote")
        indicators = data.get("indicators")
        
        if quote and indicators:
            current_price = quote.price
            atr = getattr(indicators, 'atr', 50) or 50
            if final_signal == SignalType.LONG:
                stop_loss = current_price - 2 * atr
                target_price = current_price + 3 * atr
            elif final_signal == SignalType.SHORT:
                stop_loss = current_price + 2 * atr
                target_price = current_price - 3 * atr
            else:
                stop_loss = current_price - atr
                target_price = current_price + atr
        else:
            stop_loss = target_price = current_price = None
        
        holding_period_map = {
            AnalysisPeriod.SHORT: "3-7个交易日",
            AnalysisPeriod.MEDIUM: "2-4周",
            AnalysisPeriod.LONG: "1个月以上"
        }
        
        return ResearchReport(
            id=f"{request.target}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            target=request.target,
            period=request.period,
            technical=indicators,
            supply_demand=data.get("supply_demand"),
            volatility=data.get("volatility"),
            bull_case=results.get("bull", "暂无"),
            bear_case=results.get("bear", "暂无"),
            debate_rounds=debate_rounds,
            final_signal=final_signal,
            confidence=confidence,
            stop_loss=round(stop_loss, 2) if stop_loss else None,
            target_price=round(target_price, 2) if target_price else None,
            holding_period=holding_period_map.get(request.period, "待定"),
            key_risks=self._extract_risks(results),
            backtest=None,
            risk=None,
            quote=quote
        )
    
    def _call_llm_sync(self, agent_key: str, context: str, task: str) -> str:
        """同步调用LLM"""
        config = AGENT_PROMPTS.get(agent_key, {})
        name = config.get("name", agent_key)
        role = config.get("role", "")
        focus = config.get("focus", "")
        
        system_prompt = f"""你是一个专业的期货市场分析师。

你的角色: {role}
专长: {focus}

分析风格: 专业、简洁、有明确观点、不废话。

背景数据:
{context}

任务: {task}

请直接给出你的分析结论，不需要客套话。"""
        
        result = llm_service.chat(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"请以{name}的身份分析上述数据。"}
            ],
            temperature=0.7,
            max_tokens=300
        )
        return result if result else f"[LLM调用失败]"
    
    def _aggregate(self, results: Dict) -> tuple:
        """汇总各Agent观点，判断最终信号"""
        bullish_count = 0
        bearish_count = 0
        
        for key, opinion in results.items():
            if not opinion:
                continue
            text = str(opinion)
            bull = sum(1 for w in ["做多", "上涨", "多头", "买入", "看多", "突破", "看涨"] if w in text)
            bear = sum(1 for w in ["做空", "下跌", "空头", "卖出", "看空", "回落", "看跌"] if w in text)
            bullish_count += bull
            bearish_count += bear
        
        if bullish_count > bearish_count + 1:
            return SignalType.LONG, min(60 + bullish_count * 5, 82)
        elif bearish_count > bullish_count + 1:
            return SignalType.SHORT, min(60 + bearish_count * 5, 82)
        elif bullish_count > bearish_count:
            return SignalType.LONG, 55
        elif bearish_count > bullish_count:
            return SignalType.SHORT, 55
        else:
            return SignalType.NEUTRAL, 50
    
    def _extract_risks(self, results: Dict) -> List[str]:
        """提取风险"""
        risks = []
        risk_words = ["风险", "止损", "注意", "谨慎", "隐患", "压力", "回调", "下跌"]
        for opinion in results.values():
            if not opinion:
                continue
            for word in risk_words:
                if word in str(opinion):
                    # 提取包含风险词的句子
                    for sent in str(opinion).split("。"):
                        if word in sent and len(sent) > 5:
                            risks.append(sent.strip()[:80])
                            break
        return list(set(risks))[:5]
