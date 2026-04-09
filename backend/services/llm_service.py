"""
LLM 服务 - 支持 DeepSeek / OpenAI 兼容 API
"""
import os
import json
import urllib.request
import urllib.error
from typing import Optional, List, Dict

# 默认使用 DeepSeek，可配置为 OpenAI兼容端点
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "sk-0dda1d0ad8f0497c9470b76df01b5a39")
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
MODEL_NAME = "deepseek-chat"

# 备用：OpenAI兼容
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
OPENAI_BASE_URL = "https://api.openai.com/v1"


class LLMService:
    """LLM 服务封装"""
    
    def __init__(self, api_key: str = "", base_url: str = "", model: str = ""):
        self.api_key = api_key or DEEPSEEK_API_KEY
        self.base_url = base_url or DEEPSEEK_BASE_URL
        self.model = model or MODEL_NAME
    
    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 1000,
        stream: bool = False
    ) -> Optional[str]:
        """
        发送对话请求，返回回复内容
        messages: [{'role': 'user/assistant/system', 'content': '...'}]
        """
        if not self.api_key:
            return None
        
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream
        }
        
        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode(),
            headers=headers,
            method="POST"
        )
        
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                result = json.loads(resp.read())
                return result["choices"][0]["message"]["content"]
        except Exception as e:
            print(f"LLM request failed: {e}")
            return None
    
    def chat_with_context(
        self,
        system_prompt: str,
        user_message: str,
        context_data: Dict = None,
        temperature: float = 0.7
    ) -> Optional[str]:
        """带上下文的对话"""
        messages = [{"role": "system", "content": system_prompt}]
        
        if context_data:
            # 把行情数据注入上下文
            context_str = self._format_context(context_data)
            messages.append({
                "role": "system",
                "content": f"当前市场数据:\n{context_str}"
            })
        
        messages.append({"role": "user", "content": user_message})
        
        return self.chat(messages, temperature=temperature)
    
    def _format_context(self, data: Dict) -> str:
        """格式化数据为可读文本"""
        lines = []
        if "quote" in data and data["quote"]:
            q = data["quote"]
            lines.append(f"- {q.get('name', '')}: 现价{q.get('price', '')} "
                        f"涨跌{q.get('change_pct', '')}%")
        if "indicators" in data and data["indicators"]:
            i = data["indicators"]
            lines.append(f"- MA5:{i.get('ma5', '')} MA20:{i.get('ma20', '')} "
                        f"RSI:{i.get('rsi', '')} MACD:{i.get('macd', '')}")
        if "volatility" in data and data["volatility"]:
            v = data["volatility"]
            lines.append(f"- HV20:{v.get('hv_20', '')}% IV:{v.get('iv', '')}% "
                        f"IV Rank:{v.get('iv_rank', '')}%")
        if "supply_demand" in data and data["supply_demand"]:
            sd = data["supply_demand"]
            lines.append(f"- 库存:{sd.get('inventory', '')} "
                        f"趋势:{sd.get('inventory_trend', '')} "
                        f"产能:{sd.get('capacity_utilization', '')}%")
        return "\n".join(lines)


# 全局实例（key 后面配置）
llm_service = LLMService()
