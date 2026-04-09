"""
Agents 包初始化
"""
from agents.market_observer import MarketObserverAgent
from agents.technical_analyst import TechnicalAnalystAgent
from agents.supply_demand_analyst import SupplyDemandAnalystAgent
from agents.volatility_analyst import VolatilityAnalystAgent
from agents.strategy_hunter import StrategyHunterAgent
from agents.backtest_engineer import BacktestEngineerAgent
from agents.risk_analyst import RiskAnalystAgent
from agents.skeptic import SkepticAgent

__all__ = [
    "MarketObserverAgent",
    "TechnicalAnalystAgent",
    "SupplyDemandAnalystAgent",
    "VolatilityAnalystAgent",
    "StrategyHunterAgent",
    "BacktestEngineerAgent",
    "RiskAnalystAgent",
    "SkepticAgent",
]
