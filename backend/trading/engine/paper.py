"""
模拟交易引擎 (Paper Trading)
在真实市场环境中运行，但订单不会真正执行
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid
import logging

from .base import TradingEngineBase, Order, OrderDirection, OrderStatus, Position

logger = logging.getLogger(__name__)


class PaperTradingEngine(TradingEngineBase):
    """
    模拟交易引擎
    """

    def __init__(self, config: Optional[Dict] = None):
        super().__init__("paper", config)

        self.config = config or {
            "initial_capital": 1000000,
            "max_position_ratio": 0.8,
            "single_stock_max": 0.1,
        }

        self.cash = self.config["initial_capital"]
        self.positions: Dict[str, Position] = {}
        self.orders: List[Order] = []
        self.trades: List[Dict] = []
        self.order_history: List[Dict] = []

    async def initialize(self) -> bool:
        """初始化模拟交易引擎"""
        logger.info(f"PaperTradingEngine 初始化，资金: {self.cash}")
        return True

    async def submit_order(
        self, code: str, direction: str, price: float, volume: int, order_type: str = "LIMIT"
    ) -> Dict[str, Any]:
        """
        提交订单
        """
        # 验证
        validation = self._validate_order(code, direction, price, volume)
        if not validation["valid"]:
            return {"status": "rejected", "reason": validation["reason"]}

        # 创建订单
        order_id = str(uuid.uuid4())[:8]
        order = Order(
            order_id=order_id,
            code=code,
            direction=OrderDirection(direction),
            price=price,
            volume=volume,
            order_type=order_type,
            status=OrderStatus.PENDING,
        )

        self.orders.append(order)

        logger.info(f"订单已提交: {order_id} {direction} {code} {volume}@{price}")

        return {"order_id": order_id, "status": "pending", "message": "订单已提交，等待成交"}

    async def cancel_order(self, order_id: str) -> Dict[str, Any]:
        """
        取消订单
        """
        for order in self.orders:
            if order.order_id == order_id and order.status == OrderStatus.PENDING:
                order.status = OrderStatus.CANCELLED
                logger.info(f"订单已取消: {order_id}")
                return {"order_id": order_id, "status": "cancelled"}

        return {"order_id": order_id, "status": "not_found"}

    async def get_positions(self) -> List[Dict]:
        """获取当前持仓"""
        return [
            {
                "code": code,
                "volume": pos.volume,
                "cost_price": pos.cost_price,
                "market_value": pos.market_value,
                "profit_loss": pos.profit_loss,
                "profit_pct": pos.profit_pct,
            }
            for code, pos in self.positions.items()
        ]

    async def get_account(self) -> Dict[str, Any]:
        """获取账户状态"""
        total_market_value = sum(p.market_value for p in self.positions.values())
        total_profit = sum(p.profit_loss for p in self.positions.values())

        return {
            "total_asset": self.cash + total_market_value,
            "available_cash": self.cash,
            "market_value": total_market_value,
            "total_profit": total_profit,
            "positions_count": len(self.positions),
        }

    async def get_orders(self, status: Optional[str] = None) -> List[Dict]:
        """获取订单列表"""
        orders = self.orders
        if status:
            orders = [o for o in orders if o.status.value == status.upper()]
        return [self._order_to_dict(o) for o in orders]

    async def run_market_scan(self, market_data: Dict[str, Any]):
        """
        执行市场扫描，处理挂单
        """
        for order in self.orders:
            if order.status != OrderStatus.PENDING:
                continue

            code = order.code
            if code not in market_data:
                continue

            current_price = market_data[code]

            # 模拟成交逻辑
            filled = False
            if order.direction == OrderDirection.BUY and current_price <= order.price:
                filled = True
            elif order.direction == OrderDirection.SELL and current_price >= order.price:
                filled = True

            if filled:
                await self._execute_order(order, current_price)

    async def _execute_order(self, order: Order, current_price: float):
        """
        执行订单(模拟)
        """
        cost = current_price * order.volume

        if order.direction == OrderDirection.BUY:
            self.cash -= cost
            # 更新持仓
            if order.code not in self.positions:
                self.positions[order.code] = Position(order.code)

            pos = self.positions[order.code]
            total_cost = pos.cost_price * pos.volume + current_price * order.volume
            pos.volume += order.volume
            pos.cost_price = total_cost / pos.volume
            pos.market_value = pos.volume * current_price
            pos.profit_loss = (current_price - pos.cost_price) * pos.volume
            pos.profit_pct = (current_price - pos.cost_price) / pos.cost_price * 100

        else:  # SELL
            self.cash += cost
            if order.code in self.positions:
                pos = self.positions[order.code]
                pos.volume -= order.volume
                pos.profit_loss = (current_price - pos.cost_price) * pos.volume
                pos.profit_pct = (current_price - pos.cost_price) / pos.cost_price * 100

                if pos.volume == 0:
                    del self.positions[order.code]

        order.status = OrderStatus.FILLED
        order.filled_price = current_price
        order.filled_volume = order.volume

        # 记录成交
        self.trades.append(
            {
                "trade_id": str(uuid.uuid4())[:8],
                "order_id": order.order_id,
                "code": order.code,
                "direction": order.direction.value,
                "price": current_price,
                "volume": order.volume,
                "timestamp": datetime.now().isoformat(),
            }
        )

        logger.info(f"订单成交: {order.order_id} {order.code} {order.volume}@{current_price}")

    def _validate_order(self, code: str, direction: str, price: float, volume: int) -> Dict:
        """验证订单"""
        # 检查价格
        if price <= 0:
            return {"valid": False, "reason": "价格必须大于0"}

        # 检查数量
        if volume <= 0:
            return {"valid": False, "reason": "数量必须大于0"}

        # 检查买入资金
        if direction.upper() == "BUY":
            cost = price * volume
            if cost > self.cash:
                return {"valid": False, "reason": "资金不足"}

            # 检查仓位限制
            if code in self.positions:
                current_value = self.positions[code].market_value
                total_value = self.cash + sum(p.market_value for p in self.positions.values())
                new_value = current_value + cost
                if new_value / total_value > self.config["single_stock_max"]:
                    return {"valid": False, "reason": "超过单票仓位限制"}

        # 检查卖出数量
        if direction.upper() == "SELL":
            if code not in self.positions:
                return {"valid": False, "reason": "没有持仓"}
            if volume > self.positions[code].volume:
                return {"valid": False, "reason": "卖出数量超过持仓"}

        return {"valid": True}

    def _order_to_dict(self, order: Order) -> Dict:
        """将订单转为字典"""
        return {
            "order_id": order.order_id,
            "code": order.code,
            "direction": order.direction.value,
            "price": order.price,
            "volume": order.volume,
            "filled_volume": order.filled_volume,
            "filled_price": order.filled_price,
            "status": order.status.value,
            "created_at": order.created_at.isoformat(),
        }
