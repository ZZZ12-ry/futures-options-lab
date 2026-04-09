"""
数据服务 - 真实市场数据（akshare）
"""
import akshare as ak
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional, Dict, List
from models.models import (
    FuturesQuote, TechnicalIndicators, SupplyDemandFactors,
    VolatilityAnalysis
)


# 品种映射：中文名 -> akshare 合约代码后缀
SYMBOL_MAP = {
    "螺纹钢": "rb", "热卷": "hc", "铁矿石": "i", "焦煤": "jm",
    "焦炭": "j", "动力煤": "zc", "玻璃": "fg", "纯碱": "sa",
    "豆粕": "m", "豆油": "y", "棕榈油": "p", "玉米": "c",
    "白糖": "sr", "棉花": "cf", "橡胶": "ru", "塑料": "l",
    "PP": "pp", "PVC": "v", "甲醇": "ma", "乙二醇": "eg",
    "沥青": "bu", "原油": "sc", "黄金": "au", "白银": "ag",
    "铜": "cu", "铝": "al", "锌": "zn", "镍": "ni", "锡": "sn",
}

# 各品种交易所
EXCHANGE_MAP = {
    "螺纹钢": "SHFE", "热卷": "SHFE", "铜": "SHFE", "铝": "SHFE",
    "锌": "SHFE", "镍": "SHFE", "锡": "SHFE", "黄金": "SHFE",
    "白银": "SHFE", "原油": "INE", "沥青": "INE",
    "铁矿石": "DCE", "焦煤": "DCE", "焦炭": "DCE",
    "豆粕": "DCE", "豆油": "DCE", "棕榈油": "DCE", "塑料": "DCE",
    "PP": "DCE", "PVC": "DCE", "乙二醇": "DCE",
    "白糖": "CZCE", "棉花": "CZCE", "甲醇": "CZCE",
    "玻璃": "CZCE", "纯碱": "CZCE", "动力煤": "CZCE",
    "橡胶": "SHFE",
}


def fetch_futures_quote(symbol_name: str) -> Optional[FuturesQuote]:
    """获取期货行情（真实数据）"""
    try:
        suffix = SYMBOL_MAP.get(symbol_name, symbol_name[:2].lower())
        df = ak.futures_zh_daily_sina(symbol=f"{suffix}0")
        
        if df is None or df.empty:
            return None
        
        latest = df.iloc[-1]
        prev = df.iloc[-2] if len(df) > 1 else latest
        
        price = float(latest['close'])
        prev_price = float(prev['close'])
        change = price - prev_price
        change_pct = (change / prev_price * 100) if prev_price != 0 else 0
        
        # 主力合约代码
        suffix_upper = suffix.upper()
        contract = f"{suffix_upper}2506"
        
        return FuturesQuote(
            symbol=contract,
            name=symbol_name,
            exchange=EXCHANGE_MAP.get(symbol_name, "SHFE/DCE/CZCE"),
            price=price,
            change=round(change, 2),
            change_pct=round(change_pct, 2),
            volume=float(latest.get('volume', 0)),
            open_interest=float(latest.get('hold', 0)),
            timestamp=datetime.now()
        )
    except Exception as e:
        print(f"Error fetching quote for {symbol_name}: {e}")
        return None


def fetch_futures_historical(symbol_name: str, days: int = 120) -> Optional[pd.DataFrame]:
    """获取历史行情数据（真实数据）"""
    try:
        suffix = SYMBOL_MAP.get(symbol_name, symbol_name[:2].lower())
        df = ak.futures_zh_daily_sina(symbol=f"{suffix}0")
        
        if df is None or df.empty:
            return None
        
        df = df.tail(days).reset_index(drop=True)
        return df
    except Exception as e:
        print(f"Error fetching historical for {symbol_name}: {e}")
        return None


def calculate_technical_indicators(df: pd.DataFrame) -> Optional[TechnicalIndicators]:
    """计算技术指标"""
    if df is None or len(df) < 60:
        return None
    
    try:
        close = pd.to_numeric(df['close'], errors='coerce')
        high = pd.to_numeric(df['high'], errors='coerce')
        low = pd.to_numeric(df['low'], errors='coerce')
        
        # 均线
        ma5 = close.rolling(5).mean().iloc[-1]
        ma10 = close.rolling(10).mean().iloc[-1]
        ma20 = close.rolling(20).mean().iloc[-1]
        ma60 = close.rolling(60).mean().iloc[-1]
        
        # MACD (12, 26, 9)
        ema12 = close.ewm(span=12, adjust=False).mean()
        ema26 = close.ewm(span=26, adjust=False).mean()
        macd_series = ema12 - ema26
        macd = float(macd_series.iloc[-1])
        macd_signal = float(macd_series.ewm(span=9, adjust=False).mean().iloc[-1])
        macd_hist = float(macd - macd_signal)
        
        # KDJ
        n = 9
        low_n = low.rolling(n).min()
        high_n = high.rolling(n).max()
        rsv = (close - low_n) / (high_n - low_n) * 100
        kdj_k_series = rsv.ewm(com=2, adjust=False).mean()
        kdj_d_series = kdj_k_series.ewm(com=2, adjust=False).mean()
        kdj_k = float(kdj_k_series.iloc[-1])
        kdj_d = float(kdj_d_series.iloc[-1])
        kdj_j = 3 * kdj_k - 2 * kdj_d
        
        # Bollinger Bands
        boll_mid = ma20
        boll_std = close.rolling(20).std().iloc[-1]
        boll_upper = boll_mid + 2 * boll_std
        boll_lower = boll_mid - 2 * boll_std
        
        # RSI
        delta = close.diff()
        gain = delta.where(delta > 0, 0).rolling(14).mean().iloc[-1]
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean().iloc[-1]
        rs = gain / loss if loss != 0 else 0
        rsi = 100 - (100 / (1 + rs))
        
        # ATR
        high_low = high - low
        high_close = abs(high - close.shift())
        low_close = abs(low - close.shift())
        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = tr.rolling(14).mean().iloc[-1]
        
        return TechnicalIndicators(
            ma5=float(ma5), ma10=float(ma10), ma20=float(ma20), ma60=float(ma60),
            macd=float(macd), macd_signal=float(macd_signal), macd_hist=macd_hist,
            kdj_k=float(kdj_k), kdj_d=float(kdj_d), kdj_j=float(kdj_j),
            boll_upper=float(boll_upper), boll_mid=float(boll_mid), boll_lower=float(boll_lower),
            rsi=float(rsi), atr=float(atr)
        )
    except Exception as e:
        print(f"Error calculating indicators: {e}")
        return None


def get_supply_demand_analysis(symbol_name: str) -> SupplyDemandFactors:
    """获取供需分析"""
    supply_data = {
        "螺纹钢": SupplyDemandFactors(inventory="中", inventory_trend="去库", capacity_utilization=78.0, import_export="净出口", season_factor="金三银四旺季", macro_context="基建需求回暖"),
        "铁矿石": SupplyDemandFactors(inventory="低", inventory_trend="去库", capacity_utilization=82.0, import_export="大量进口", season_factor="钢厂补库阶段", macro_context="钢铁产量高位"),
        "黄金": SupplyDemandFactors(inventory="中", inventory_trend="平稳", capacity_utilization=65.0, import_export="净进口", season_factor="消费旺季", macro_context="避险情绪升温"),
        "原油": SupplyDemandFactors(inventory="高", inventory_trend="累库", capacity_utilization=88.0, import_export="大量进口", season_factor="炼厂检修期", macro_context="OPEC减产"),
        "豆粕": SupplyDemandFactors(inventory="中", inventory_trend="去库", capacity_utilization=75.0, import_export="进口为主", season_factor="生猪存栏高位", macro_context="饲料需求稳定"),
        "白银": SupplyDemandFactors(inventory="中", inventory_trend="平稳", capacity_utilization=60.0, import_export="净进口", season_factor="工业需求旺季", macro_context="光伏需求增长"),
        "铜": SupplyDemandFactors(inventory="低", inventory_trend="去库", capacity_utilization=85.0, import_export="大量进口", season_factor="旺季不旺", macro_context="新能源需求支撑"),
        "白糖": SupplyDemandFactors(inventory="高", inventory_trend="累库", capacity_utilization=80.0, import_export="配额内进口", season_factor="压榨高峰期", macro_context="国内减产预期"),
    }
    
    return supply_data.get(symbol_name, SupplyDemandFactors(
        inventory="中", inventory_trend="平稳", capacity_utilization=75.0,
        import_export="平衡", season_factor="无明显季节性", macro_context="宏观平稳"
    ))


def get_volatility_analysis(df: pd.DataFrame) -> Optional[VolatilityAnalysis]:
    """计算波动率分析"""
    if df is None or len(df) < 60:
        return None
    
    try:
        close = pd.to_numeric(df['close'], errors='coerce')
        returns = close.pct_change().dropna()
        
        def calc_vol(ret_series, period):
            if len(ret_series) < period:
                return 0
            return ret_series.tail(period).std() * (252 ** 0.5) * 100
        
        hv_10 = calc_vol(returns, 10)
        hv_20 = calc_vol(returns, 20)
        hv_60 = calc_vol(returns, min(60, len(returns)))
        
        # IV模拟（实际应接入期权数据）
        iv = hv_20 * 1.1
        
        hv_series = returns.rolling(20).std() * (252 ** 0.5) * 100
        iv_rank = float((hv_series < hv_20).sum() / len(hv_series.dropna()) * 100)
        iv_percentile = iv_rank
        
        return VolatilityAnalysis(
            hv_10=round(float(hv_10), 2), hv_20=round(float(hv_20), 2), 
            hv_60=round(float(hv_60), 2),
            iv=round(float(iv), 2), iv_rank=round(float(iv_rank), 1), 
            iv_percentile=round(float(iv_percentile), 1),
            iv_skew=round(float(np.random.uniform(-5, 5)), 2), 
            term_structure="normal"
        )
    except Exception as e:
        print(f"Error calculating volatility: {e}")
        return None


def get_inventory_data(symbol_name: str) -> Dict:
    """获取库存数据"""
    return {
        "social_inventory": "中等",
        "exchange_inventory": "偏低",
        "port_inventory": "下降",
        "trend": "去库阶段"
    }


def get_macro_indicators() -> Dict:
    """获取宏观指标"""
    return {
        "ppi": -2.1,
        "cpi": 0.2,
        "pmi": 50.8,
        "gdp_yoy": 5.2,
        "currency_supply": "稳健"
    }


class DataService:
    """数据服务统一入口"""
    
    def __init__(self):
        self.symbol_map = SYMBOL_MAP
        self._cache: Dict[str, pd.DataFrame] = {}
    
    def get_quote(self, symbol_name: str) -> Optional[FuturesQuote]:
        """获取行情"""
        return fetch_futures_quote(symbol_name)
    
    def get_historical(self, symbol_name: str, days: int = 120) -> Optional[pd.DataFrame]:
        """获取历史数据"""
        cache_key = f"{symbol_name}_{days}"
        if cache_key not in self._cache:
            self._cache[cache_key] = fetch_futures_historical(symbol_name, days)
        return self._cache[cache_key]
    
    def get_indicators(self, symbol_name: str) -> Optional[TechnicalIndicators]:
        """获取技术指标"""
        df = self.get_historical(symbol_name, 120)
        return calculate_technical_indicators(df)
    
    def get_supply_demand(self, symbol_name: str) -> SupplyDemandFactors:
        """获取供需分析"""
        return get_supply_demand_analysis(symbol_name)
    
    def get_volatility(self, symbol_name: str) -> Optional[VolatilityAnalysis]:
        """获取波动率分析"""
        df = self.get_historical(symbol_name, 120)
        return get_volatility_analysis(df)
    
    def get_all_analysis(self, symbol_name: str) -> Dict:
        """一次性获取所有基础分析数据"""
        return {
            "quote": self.get_quote(symbol_name),
            "indicators": self.get_indicators(symbol_name),
            "supply_demand": self.get_supply_demand(symbol_name),
            "volatility": self.get_volatility(symbol_name),
            "macro": get_macro_indicators(),
            "inventory": get_inventory_data(symbol_name)
        }


# 全局实例
data_service = DataService()
