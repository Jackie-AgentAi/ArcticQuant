"""
回测结果分析技能
"""

from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np
from .base import BaseSkill
import logging

logger = logging.getLogger(__name__)


class BacktestAnalysisSkill(BaseSkill):
    """
    提供深入的回测绩效分析功能
    """

    def __init__(self, name: str = "backtest_analysis", config: Optional[Dict[str, Any]] = None):
        super().__init__(name, config)

    async def run(
        self, nav_history: List[Dict[str, Any]], trades: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        运行绩效分析
        """
        if not nav_history:
            return {"error": "无净值历史数据"}

        df_nav = pd.DataFrame(nav_history)
        df_nav["date"] = pd.to_datetime(df_nav["date"])
        df_nav = df_nav.set_index("date")

        # 1. 基础收益指标
        total_return = (df_nav["nav"].iloc[-1] / df_nav["nav"].iloc[0]) - 1
        days = (df_nav.index[-1] - df_nav.index[0]).days
        annual_return = (1 + total_return) ** (365.0 / days) - 1 if days > 0 else 0

        # 2. 风险指标
        daily_returns = df_nav["nav"].pct_change().dropna()
        volatility = daily_returns.std() * np.sqrt(252)

        # 最大回撤
        cum_max = df_nav["nav"].cummax()
        drawdown = (df_nav["nav"] - cum_max) / cum_max
        max_drawdown = drawdown.min()

        # 夏普比率 (无风险利率假定为 3%)
        risk_free = 0.03
        excess_return = annual_return - risk_free
        sharpe_ratio = excess_return / volatility if volatility > 0 else 0

        # 3. 交易统计
        df_trades = pd.DataFrame(trades)
        win_rate = 0
        profit_loss_ratio = 0

        if not df_trades.empty and "profit_loss" in df_trades.columns:
            wins = df_trades[df_trades["profit_loss"] > 0]
            losses = df_trades[df_trades["profit_loss"] < 0]

            win_rate = len(wins) / len(df_trades) if len(df_trades) > 0 else 0

            avg_win = wins["profit_loss"].mean() if not wins.empty else 0
            avg_loss = abs(losses["profit_loss"].mean()) if not losses.empty else 1
            profit_loss_ratio = avg_win / avg_loss

        return {
            "total_return": float(total_return),
            "annual_return": float(annual_return),
            "volatility": float(volatility),
            "max_drawdown": float(max_drawdown),
            "sharpe_ratio": float(sharpe_ratio),
            "win_rate": float(win_rate),
            "profit_loss_ratio": float(profit_loss_ratio),
            "total_trades": len(trades),
        }
