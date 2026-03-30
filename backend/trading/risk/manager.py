"""
风险管理器
负责交易风险控制
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
import logging

from ..engine.base import Order, OrderDirection, Position

logger = logging.getLogger(__name__)


@dataclass
class RiskConfig:
    """风险配置"""

    max_position_ratio: float = 0.8  # 最大总仓位
    single_stock_max: float = 0.1  # 单票最大仓位
    sector_max: float = 0.3  # 单行业最大仓位
    take_profit: float = 0.15  # 止盈
    stop_loss: float = 0.08  # 止损
    trailing_stop: float = 0.05  # 移动止损
    daily_loss_limit: float = 0.03  # 日亏损限制
    weekly_loss_limit: float = 0.08  # 周亏损限制
    max_trades_per_day: int = 20  # 每日最大交易次数
    max_order_value: float = 500000  # 单笔最大金额


@dataclass
class RiskCheckResult:
    """风险检查结果"""

    allowed: bool
    reason: str = ""
    adjusted_price: Optional[float] = None
    adjusted_volume: Optional[int] = None


class RiskManager:
    """
    风险管理器
    """

    def __init__(self, config: Optional[RiskConfig] = None):
        self.config = config or RiskConfig()
        self.daily_stats = {"trades_count": 0, "realized_pnl": 0.0, "start_asset": 0.0}
        self.peak_asset = 0.0
        self.last_stop_check = {}

    def check_order(
        self,
        order: Order,
        positions: Dict[str, Position],
        total_asset: float,
        current_prices: Dict[str, float],
    ) -> RiskCheckResult:
        """
        检查订单风险
        """
        code = order.code
        current_price = current_prices.get(code, order.price)
        order_value = order.price * order.volume

        # 1. 检查单笔金额限制
        if order_value > self.config.max_order_value:
            return RiskCheckResult(
                allowed=False,
                reason=f"单笔金额 {order_value} 超过限制 {self.config.max_order_value}",
            )

        # 2. 检查每日交易次数
        if self.daily_stats["trades_count"] >= self.config.max_trades_per_day:
            return RiskCheckResult(
                allowed=False, reason=f"今日交易次数已达上限 {self.config.max_trades_per_day}"
            )

        # 3. 检查总仓位
        current_position_value = positions.get(code, Position(code)).market_value
        total_position_value = sum(p.market_value for p in positions.values())
        new_total = total_position_value + order_value

        if new_total / total_asset > self.config.max_position_ratio:
            return RiskCheckResult(
                allowed=False,
                reason=f"总仓位 {new_total / total_asset:.1%} 超过限制 {self.config.max_position_ratio:.1%}",
            )

        # 4. 检查单票仓位
        if order.direction == OrderDirection.BUY:
            new_position = current_position_value + order_value
            if new_position / total_asset > self.config.single_stock_max:
                max_volume = (
                    int(
                        (self.config.single_stock_max * total_asset - current_position_value)
                        / order.price
                        / 100
                    )
                    * 100
                )
                if max_volume <= 0:
                    return RiskCheckResult(allowed=False, reason=f"单票仓位超限")
                return RiskCheckResult(
                    allowed=True, adjusted_volume=max_volume, reason=f"调整仓位至 {max_volume} 股"
                )

        # 5. 检查资金是否充足 (买入时)
        if order.direction == OrderDirection.BUY:
            available_cash = total_asset - total_position_value
            if order_value > available_cash:
                max_volume = int(available_cash / order.price / 100) * 100
                return RiskCheckResult(
                    allowed=True,
                    adjusted_volume=max_volume,
                    reason=f"资金不足，调整至 {max_volume} 股",
                )

        return RiskCheckResult(allowed=True)

    def check_position_risk(
        self, code: str, position: Position, current_price: float, total_asset: float
    ) -> Dict[str, Any]:
        """
        检查持仓风险，决定是否需要止盈止损
        """
        if position.volume == 0:
            return {"action": "none", "reason": "无持仓"}

        # 计算浮动盈亏
        if position.cost_price > 0:
            profit_pct = (current_price - position.cost_price) / position.cost_price
        else:
            profit_pct = 0

        # 止盈检查
        if profit_pct >= self.config.take_profit:
            return {"action": "SELL", "code": code, "reason": "触发止盈", "profit_pct": profit_pct}

        # 止损检查
        if profit_pct <= -self.config.stop_loss:
            return {"action": "SELL", "code": code, "reason": "触发止损", "profit_pct": profit_pct}

        # 移动止损检查
        if code in self.last_stop_check:
            if current_price < self.last_stop_check[code]:
                return {
                    "action": "SELL",
                    "code": code,
                    "reason": "触发移动止损",
                    "profit_pct": profit_pct,
                }

        return {"action": "none", "code": code, "reason": "正常"}

    def check_daily_loss(self, current_asset: float) -> Dict[str, Any]:
        """
        检查是否触发日亏损限制
        """
        if self.daily_stats["start_asset"] == 0:
            self.daily_stats["start_asset"] = current_asset
            self.peak_asset = current_asset
            return {"action": "none", "reason": "开盘检查"}

        # 更新峰值
        if current_asset > self.peak_asset:
            self.peak_asset = current_asset

        # 计算当日亏损
        daily_return = (current_asset - self.daily_stats["start_asset"]) / self.daily_stats[
            "start_asset"
        ]

        if daily_return <= -self.config.daily_loss_limit:
            return {"action": "STOP_TRADING", "reason": "触发日亏损限制", "loss_pct": daily_return}

        # 计算回撤
        drawdown = (self.peak_asset - current_asset) / self.peak_asset
        if drawdown >= 0.1:  # 10%回撤警告
            logger.warning(f"回撤达到 {drawdown:.1%}，请注意风险")

        return {"action": "none", "reason": "正常"}

    def record_trade(self, direction: str, volume: int, pnl: float = 0.0):
        """
        记录交易
        """
        if direction == "BUY" or direction == "SELL":
            self.daily_stats["trades_count"] += 1

        if pnl != 0:
            self.daily_stats["realized_pnl"] += pnl

    def reset_daily_stats(self, start_asset: float):
        """
        重置每日统计
        """
        self.daily_stats = {"trades_count": 0, "realized_pnl": 0.0, "start_asset": start_asset}
        self.peak_asset = start_asset
        self.last_stop_check = {}

    def get_risk_summary(self) -> Dict[str, Any]:
        """
        获取风险摘要
        """
        return {
            "daily_trades": self.daily_stats["trades_count"],
            "daily_pnl": self.daily_stats["realized_pnl"],
            "max_position_ratio": self.config.max_position_ratio,
            "single_stock_max": self.config.single_stock_max,
            "take_profit": self.config.take_profit,
            "stop_loss": self.config.stop_loss,
            "daily_loss_limit": self.config.daily_loss_limit,
        }
