"""
绩效分析器
多维度回测结果分析
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime, date
import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)


@dataclass
class PerformanceMetrics:
    """绩效指标"""

    # 收益指标
    total_return: float = 0.0
    annual_return: float = 0.0
    monthly_returns: Dict[str, float] = field(default_factory=dict)

    # 风险指标
    volatility: float = 0.0
    max_drawdown: float = 0.0
    max_drawdown_duration: int = 0  # 天数
    max_drawdown_start: Optional[date] = None
    max_drawdown_end: Optional[date] = None

    # 风险调整收益
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    calmar_ratio: float = 0.0

    # 交易统计
    total_trades: int = 0
    win_trades: int = 0
    lose_trades: int = 0
    win_rate: float = 0.0

    # 盈亏统计
    avg_win: float = 0.0
    avg_loss: float = 0.0
    profit_factor: float = 0.0
    avg_trade_return: float = 0.0

    # 持仓统计
    avg_position_days: float = 0.0
    max_consecutive_wins: int = 0
    max_consecutive_losses: int = 0


class PerformanceAnalyzer:
    """
    绩效分析器
    """

    def __init__(self, daily_returns: pd.Series, trades: List[Dict] = None):
        self.daily_returns = daily_returns
        self.trades = trades or []
        self.metrics = PerformanceMetrics()

    def analyze(self) -> PerformanceMetrics:
        """执行完整分析"""
        self._calculate_returns()
        self._calculate_risk()
        self._calculate_risk_adjusted()
        self._calculate_trading_stats()
        self._calculate_position_stats()

        return self.metrics

    def _calculate_returns(self):
        """计算收益指标"""
        if len(self.daily_returns) == 0:
            return

        # 总收益
        self.metrics.total_return = (1 + self.daily_returns).prod() - 1

        # 年化收益
        days = len(self.daily_returns)
        years = days / 252
        self.metrics.annual_return = (
            ((1 + self.metrics.total_return) ** (1 / years) - 1) if years > 0 else 0
        )

        # 月度收益
        if hasattr(self.daily_returns.index, "to_period"):
            monthly = self.daily_returns.groupby(pd.Grouper(freq="M")).sum()
            self.metrics.monthly_returns = {str(period): ret for period, ret in monthly.items()}

    def _calculate_risk(self):
        """计算风险指标"""
        if len(self.daily_returns) == 0:
            return

        # 波动率
        self.metrics.volatility = self.daily_returns.std() * np.sqrt(252)

        # 最大回撤
        cumulative = (1 + self.daily_returns).cumprod()
        running_max = cumulative.cummax()
        drawdown = (cumulative - running_max) / running_max
        self.metrics.max_drawdown = drawdown.min()

        # 最大回撤持续时间
        in_drawdown = drawdown < 0
        max_duration = 0
        current_duration = 0

        for is_dd in in_drawdown:
            if is_dd:
                current_duration += 1
                max_duration = max(max_duration, current_duration)
            else:
                current_duration = 0

        self.metrics.max_drawdown_duration = max_duration

        # 回撤区间
        dd_idx = drawdown.idxmin()
        if hasattr(dd_idx, "date"):
            self.metrics.max_drawdown_end = dd_idx.date() if hasattr(dd_idx, "date") else dd_idx

            # 找到回撤开始的日期
            peak_idx = running_max[:dd_idx].idxmax()
            self.metrics.max_drawdown_start = (
                peak_idx.date() if hasattr(peak_idx, "date") else peak_idx
            )

    def _calculate_risk_adjusted(self):
        """计算风险调整收益指标"""
        if len(self.daily_returns) == 0 or self.metrics.volatility == 0:
            return

        # 夏普比率 (假设无风险利率 3%)
        rf = 0.03 / 252
        excess_returns = self.daily_returns - rf
        self.metrics.sharpe_ratio = excess_returns.mean() / self.daily_returns.std() * np.sqrt(252)

        # 索提诺比率 (只考虑下行风险)
        downside_returns = self.daily_returns[self.daily_returns < 0]
        downside_std = downside_returns.std() if len(downside_returns) > 0 else 0
        if downside_std > 0:
            self.metrics.sortino_ratio = (self.metrics.annual_return - 0.03) / (
                downside_std * np.sqrt(252)
            )

        # 卡玛比率
        if self.metrics.max_drawdown != 0:
            self.metrics.calmar_ratio = abs(self.metrics.annual_return) / abs(
                self.metrics.max_drawdown
            )

    def _calculate_trading_stats(self):
        """计算交易统计"""
        if not self.trades:
            # 从日收益推断
            positive_days = (self.daily_returns > 0).sum()
            negative_days = (self.daily_returns < 0).sum()

            self.metrics.win_trades = positive_days
            self.metrics.lose_trades = negative_days
            self.metrics.total_trades = positive_days + negative_days
            self.metrics.win_rate = (
                positive_days / self.metrics.total_trades if self.metrics.total_trades > 0 else 0
            )

            return

        # 从实际交易记录计算
        wins = [t for t in self.trades if t.get("profit", 0) > 0]
        losses = [t for t in self.trades if t.get("profit", 0) <= 0]

        self.metrics.win_trades = len(wins)
        self.metrics.lose_trades = len(losses)
        self.metrics.total_trades = len(self.trades)
        self.metrics.win_rate = len(wins) / len(self.trades) if self.trades else 0

        # 平均盈亏
        self.metrics.avg_win = np.mean([t.get("profit", 0) for t in wins]) if wins else 0
        self.metrics.avg_loss = np.mean([t.get("profit", 0) for t in losses]) if losses else 0

        # 盈亏比
        self.metrics.profit_factor = (
            abs(sum([t.get("profit", 0) for t in wins]) / sum([t.get("profit", 0) for t in losses]))
            if losses and sum([t.get("profit", 0) for t in losses]) != 0
            else 0
        )

        # 平均交易收益
        self.metrics.avg_trade_return = (
            np.mean([t.get("return", 0) for t in self.trades]) if self.trades else 0
        )

        # 连胜连负
        consecutive = 0
        max_wins = 0
        max_losses = 0

        for t in self.trades:
            if t.get("profit", 0) > 0:
                consecutive = consecutive + 1 if consecutive > 0 else 1
                max_wins = max(max_wins, consecutive)
            else:
                consecutive = consecutive - 1 if consecutive < 0 else -1
                max_losses = max(max_losses, abs(consecutive))

        self.metrics.max_consecutive_wins = max_wins
        self.metrics.max_consecutive_losses = max_losses

    def _calculate_position_stats(self):
        """计算持仓统计"""
        # 简化的持仓天数计算
        if self.trades:
            holding_days = []
            for t in self.trades:
                if "entry_date" in t and "exit_date" in t:
                    entry = t["entry_date"]
                    exit = t["exit_date"]
                    if isinstance(entry, str):
                        entry = datetime.fromisoformat(entry).date()
                    if isinstance(exit, str):
                        exit = datetime.fromisoformat(exit).date()
                    holding_days.append((exit - entry).days)

            self.metrics.avg_position_days = np.mean(holding_days) if holding_days else 0

    def generate_report(self) -> Dict[str, Any]:
        """生成分析报告"""
        return {
            "summary": {
                "total_return": f"{self.metrics.total_return * 100:.2f}%",
                "annual_return": f"{self.metrics.annual_return * 100:.2f}%",
                "sharpe_ratio": f"{self.metrics.sharpe_ratio:.2f}",
                "max_drawdown": f"{self.metrics.max_drawdown * 100:.2f}%",
                "win_rate": f"{self.metrics.win_rate * 100:.2f}%",
            },
            "risk": {
                "volatility": f"{self.metrics.volatility * 100:.2f}%",
                "sortino_ratio": f"{self.metrics.sortino_ratio:.2f}",
                "calmar_ratio": f"{self.metrics.calmar_ratio:.2f}",
                "max_drawdown_duration": f"{self.metrics.max_drawdown_duration}天",
            },
            "trading": {
                "total_trades": self.metrics.total_trades,
                "win_trades": self.metrics.win_trades,
                "lose_trades": self.metrics.lose_trades,
                "profit_factor": f"{self.metrics.profit_factor:.2f}",
                "avg_win": f"{self.metrics.avg_win:.2f}",
                "avg_loss": f"{self.metrics.avg_loss:.2f}",
            },
            "monthly_returns": self.metrics.monthly_returns,
        }

    def compare_with_benchmark(self, benchmark_returns: pd.Series) -> Dict[str, Any]:
        """与基准对比"""
        # 计算超额收益
        if len(self.daily_returns) == len(benchmark_returns):
            excess_returns = self.daily_returns.values - benchmark_returns.values
            excess_cumulative = (1 + pd.Series(excess_returns)).cumprod()

            # 信息比率
            tracking_error = np.std(excess_returns) * np.sqrt(252)
            information_ratio = (
                (excess_cumulative.iloc[-1] - 1) / tracking_error if tracking_error > 0 else 0
            )

            return {
                "excess_return": excess_cumulative.iloc[-1] - 1,
                "tracking_error": tracking_error,
                "information_ratio": information_ratio,
                "win_rate_vs_benchmark": (excess_returns > 0).sum() / len(excess_returns),
            }

        return {}
