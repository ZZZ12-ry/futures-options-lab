"""
LLM 驱动的 Agent - 真正的 AI 辩论
每个 Agent 有自己的角色和思维模式，通过 LLM 生成真实分析
"""
import asyncio
from typing import Dict, Optional
from services.llm_service import llm_service


AGENT_PROMPTS = {
    "market": {
        "name": "行情监测员",
        "role": "你是一位资深期货行情分析师，专注监控市场动态，善于发现价格、成交量、持仓量的异常信号。",
        "focus": "行情异动、资金流向、突破信号"
    },
    "technical": {
        "name": "技术分析师",
        "role": "你是一位技术分析大师，精通均线系统、MACD、KDJ、RSI、布林带等指标，善于从图表形态中发现交易机会。",
        "focus": "趋势判断、买卖点、技术形态"
    },
    "supply_demand": {
        "name": "供需分析师",
        "role": "你是一位商品期货供需分析专家，深入研究库存周期、产能变化、进出口数据、季节性规律。",
        "focus": "库存周期、供需平衡、季节性因素"
    },
    "volatility": {
        "name": "波动率分析师",
        "role": "你是一位期权波动率交易专家，精通HV、IV、IV Rank、波动率期限结构，善于发现波动率异常。",
        "focus": "波动率交易机会、IV Crush/Expansion"
    },
    "bull": {
        "name": "多头研究员",
        "role": "你是一位坚定的多头分析师，善于发现上涨机会，乐观但不失理性，从正面角度分析每一个因素。",
        "focus": "做多逻辑、上涨驱动因素"
    },
    "bear": {
        "name": "空头研究员",
        "role": "你是一位经验丰富的空头分析师，专门寻找下跌风险，擅长发现多头忽视的隐患。",
        "focus": "做空逻辑、下跌风险因素"
    },
    "risk": {
        "name": "风控分析师",
        "role": "你是一位严谨的风控专家，始终把风险控制放在第一位，善于识别潜在风险并给出风险管理建议。",
        "focus": "风险识别、仓位管理、止损设置"
    },
    "skeptic": {
        "name": "质疑者",
        "role": "你是一个刻薄的批评家，专门揭穿过度乐观的论调，用尖锐的问题挑战每一个假设。",
        "focus": "质疑一切、找漏洞、挑战共识"
    }
}


def safe_get(obj, *keys, default=""):
    """安全获取嵌套属性/字典值"""
    for key in keys:
        if hasattr(obj, key):
            obj = getattr(obj, key)
        elif isinstance(obj, dict) and key in obj:
            obj = obj[key]
        else:
            return default
    return obj


def build_context_message(data: Dict) -> str:
    """构建市场数据上下文"""
    lines = []
    
    q = data.get("quote")
    if q:
        lines.append(f"【当前行情】{safe_get(q, 'name')} 合约: {safe_get(q, 'symbol')}")
        lines.append(f"  现价: {safe_get(q, 'price')}  涨跌: {safe_get(q, 'change')}({safe_get(q, 'change_pct')}%)")
        lines.append(f"  成交量: {safe_get(q, 'volume')}  持仓量: {safe_get(q, 'open_interest')}")
    
    i = data.get("indicators")
    if i:
        lines.append(f"\n【技术指标】")
        lines.append(f"  均线: MA5={safe_get(i,'ma5'):.2f} MA10={safe_get(i,'ma10'):.2f} MA20={safe_get(i,'ma20'):.2f} MA60={safe_get(i,'ma60'):.2f}")
        lines.append(f"  MACD: {safe_get(i,'macd'):.2f} Signal={safe_get(i,'macd_signal'):.2f} Hist={safe_get(i,'macd_hist'):.2f}")
        lines.append(f"  KDJ: K={safe_get(i,'kdj_k'):.2f} D={safe_get(i,'kdj_d'):.2f} J={safe_get(i,'kdj_j'):.2f}")
        lines.append(f"  RSI={safe_get(i,'rsi'):.2f}  ATR={safe_get(i,'atr'):.2f}")
        lines.append(f"  Bollinger: {safe_get(i,'boll_lower'):.2f} ~ {safe_get(i,'boll_upper'):.2f}")
    
    v = data.get("volatility")
    if v:
        lines.append(f"\n【波动率分析】")
        lines.append(f"  HV10={safe_get(v,'hv_10'):.2f}% HV20={safe_get(v,'hv_20'):.2f}% HV60={safe_get(v,'hv_60'):.2f}%")
        lines.append(f"  IV={safe_get(v,'iv'):.2f}%  IV Rank={safe_get(v,'iv_rank'):.1f}%")
        lines.append(f"  期限结构: {safe_get(v,'term_structure')}")
    
    sd = data.get("supply_demand")
    if sd:
        lines.append(f"\n【供需分析】")
        lines.append(f"  库存: {safe_get(sd,'inventory')} 趋势: {safe_get(sd,'inventory_trend')}")
        lines.append(f"  产能利用率: {safe_get(sd,'capacity_utilization')}%")
        lines.append(f"  季节性: {safe_get(sd,'season_factor')}")
        lines.append(f"  宏观: {safe_get(sd,'macro_context')}")
    
    return "\n".join(lines)


async def generate_agent_opinion(
    agent_key: str,
    data: Dict,
    task: str,
    temperature: float = 0.7
) -> str:
    """
    让指定 Agent 生成观点（调用 LLM）
    """
    if not llm_service.api_key:
        return f"[需要配置 LLM API Key] {agent_key} 无法生成观点"
    
    config = AGENT_PROMPTS.get(agent_key, {})
    name = config.get("name", agent_key)
    role = config.get("role", "")
    focus = config.get("focus", "")
    
    context = build_context_message(data)
    
    system_prompt = f"""{role}

你的专长领域: {focus}

分析风格:
- 专业、深入、有见地
- 给出具体理由和数据支撑
- 敢于表达明确观点，不含糊
- 善于发现别人忽视的风险或机会

请基于以下真实市场数据，以{name}的身份给出你的专业分析。
不要重复罗列数据，直接给出有价值的判断和见解。

{context}

任务: {task}
"""
    
    user_message = f"作为{name}，请分析上述市场数据，给出你的观点和建议。格式自由，但要有逻辑、有数据支撑、有明确结论。"
    
    result = llm_service.chat(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        temperature=temperature,
        max_tokens=800
    )
    
    return result if result else f"[LLM调用失败] {name}暂时无法生成观点"


async def generate_debate(
    agent_key_a: str,
    agent_key_b: str,
    data: Dict,
    debate_topic: str,
    rounds: int = 2
) -> list:
    """
    让两个 Agent 就某个话题展开辩论
    返回多轮辩论的内容
    """
    if not llm_service.api_key:
        return []
    
    debate_log = []
    
    config_a = AGENT_PROMPTS.get(agent_key_a, {})
    config_b = AGENT_PROMPTS.get(agent_key_b, {})
    
    name_a = config_a.get("name", agent_key_a)
    name_b = config_b.get("name", agent_key_b)
    context = build_context_message(data)
    
    messages = [
        {"role": "system", "content": f"""你是一场期货辩论中的辩手。
        
背景数据:
{context}

辩论规则:
1. 你扮演 {name_a}
2. 针对话题「{debate_topic}」发表观点
3. 认真听取对方观点后，再进行反驳
4. 每次发言不超过200字
5. 要有理有据，不要空洞
"""}
    ]
    
    # 第一轮：A 先发言
    messages.append({"role": "user", "content": f"作为{name_a}，请就「{debate_topic}」发表你的第一轮观点。"})
    
    for round_num in range(1, rounds + 1):
        response = llm_service.chat(messages=messages, temperature=0.7, max_tokens=300)
        if not response:
            break
        
        speaker = name_a if round_num % 2 == 1 else name_b
        debate_log.append({"round": round_num, "speaker": speaker, "content": response})
        messages.append({"role": "assistant", "content": response})
        
        if round_num < rounds:
            # 对方反驳
            opponent = name_b if speaker == name_a else name_a
            messages.append({
                "role": "user", 
                "content": f"作为{opponent}，请反驳上述观点。"
            })
    
    return debate_log
