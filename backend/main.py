"""
期货期权量化研究团队 - FastAPI 后端
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn
import sys

# Fix Windows Unicode
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from models.models import AnalyzeRequest, ResearchReport, FuturesQuote
from services.data_service import data_service, SYMBOL_MAP
from agents.debate_manager import DebateManager


# 全局实例
debate_manager = DebateManager()

# 研究报告存储（生产环境应使用数据库）
reports_storage: dict[str, ResearchReport] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期"""
    print("[System] Futures & Options Quant Research Lab started")
    yield
    print("[System] Shutting down...")


app = FastAPI(
    title="期货期权量化研究团队",
    description="多Agent协作的量化研究系统",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """系统状态"""
    return {
        "name": "期货期权量化研究团队",
        "version": "1.0.0",
        "status": "running",
        "agents": [
            "行情监测员",
            "技术分析师", 
            "供需分析师",
            "波动率分析师",
            "策略猎手",
            "回测工程师",
            "风控分析师",
            "质疑者"
        ],
        "supported_symbols": list(SYMBOL_MAP.keys())
    }


@app.get("/symbols")
async def get_symbols():
    """获取支持的品种列表"""
    return {
        "symbols": [
            {"name": name, "code": code}
            for name, code in SYMBOL_MAP.items()
        ]
    }


@app.get("/quote/{symbol_name}")
async def get_quote(symbol_name: str):
    """获取品种行情"""
    # 标准化品种名
    normalized = symbol_name.strip()
    if normalized not in SYMBOL_MAP and normalized not in SYMBOL_MAP.values():
        raise HTTPException(status_code=404, detail=f"不支持的品种: {symbol_name}")
    
    quote = data_service.get_quote(normalized)
    if not quote:
        raise HTTPException(status_code=404, detail=f"无法获取 {symbol_name} 的行情数据")
    
    return quote


@app.post("/analyze")
async def analyze(request: AnalyzeRequest):
    """触发完整的多Agent分析"""
    try:
        # 运行完整分析（同步，耗时较长）
        report = debate_manager.run_full_analysis(request)
        
        # 存储报告
        reports_storage[report.id] = report
        
        return report
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析过程出错: {str(e)}")


@app.get("/reports")
async def get_reports(limit: int = 20):
    """获取历史研报列表"""
    reports = list(reports_storage.values())
    reports.sort(key=lambda x: x.timestamp, reverse=True)
    return {
        "total": len(reports),
        "reports": reports[:limit]
    }


@app.get("/report/{report_id}")
async def get_report(report_id: str):
    """获取单个研报详情"""
    if report_id not in reports_storage:
        raise HTTPException(status_code=404, detail="研报不存在")
    return reports_storage[report_id]


@app.delete("/report/{report_id}")
async def delete_report(report_id: str):
    """删除研报"""
    if report_id not in reports_storage:
        raise HTTPException(status_code=404, detail="研报不存在")
    del reports_storage[report_id]
    return {"status": "deleted", "id": report_id}


@app.get("/indicators/{symbol_name}")
async def get_indicators(symbol_name: str):
    """获取技术指标"""
    indicators = data_service.get_indicators(symbol_name)
    if not indicators:
        raise HTTPException(status_code=404, detail=f"无法计算 {symbol_name} 的技术指标")
    return indicators


@app.get("/analysis/{symbol_name}")
async def get_quick_analysis(symbol_name: str):
    """快速分析（不含完整辩论流程）"""
    try:
        data = data_service.get_all_analysis(symbol_name)
        
        if not data.get("quote") or data["quote"].price == 0:
            raise HTTPException(status_code=404, detail=f"无法获取 {symbol_name} 的数据")
        
        # 简单汇总
        from models.models import AgentOpinion
        
        opinions = []
        
        # 技术面
        if data.get("indicators"):
            from agents.technical_analyst import TechnicalAnalystAgent
            ta = TechnicalAnalystAgent()
            opinions.append(ta.analyze(data["indicators"], data["quote"]))
        
        # 供需面
        if data.get("supply_demand"):
            from agents.supply_demand_analyst import SupplyDemandAnalystAgent
            sd = SupplyDemandAnalystAgent()
            opinions.append(sd.analyze(data["supply_demand"], {}, {}, symbol_name))
        
        # 波动率
        if data.get("volatility"):
            from agents.volatility_analyst import VolatilityAnalystAgent
            va = VolatilityAnalystAgent()
            opinions.append(va.analyze(data["volatility"], symbol_name))
        
        return {
            "quote": data["quote"],
            "indicators": data["indicators"],
            "supply_demand": data["supply_demand"],
            "volatility": data["volatility"],
            "macro": data.get("macro", {}),
            "opinions": opinions
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 健康检查
@app.get("/health")
async def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
