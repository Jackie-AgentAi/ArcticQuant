"""
订单管理器
负责订单的生命周期管理
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import uuid
import logging

from ..engine.base import Order, OrderDirection, OrderStatus, OrderType

logger = logging.getLogger(__name__)


class OrderManager:
    """
    订单管理器
    """

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {
            "max_pending_orders": 100,
            "order_timeout_seconds": 300,
        }
        self.orders: Dict[str, Order] = {}
        self.order_callbacks: Dict[str, List[callable]] = {}

    def create_order(
        self, code: str, direction: str, price: float, volume: int, order_type: str = "LIMIT"
    ) -> Order:
        """
        创建新订单
        """
        order_id = str(uuid.uuid4())[:8]

        order = Order(
            order_id=order_id,
            code=code,
            direction=OrderDirection(direction),
            price=price,
            volume=volume,
            order_type=OrderType(order_type),
        )

        self.orders[order_id] = order
        logger.info(f"订单创建: {order_id}")

        return order

    def get_order(self, order_id: str) -> Optional[Order]:
        """获取订单"""
        return self.orders.get(order_id)

    def get_orders_by_status(self, status: OrderStatus) -> List[Order]:
        """按状态获取订单"""
        return [o for o in self.orders.values() if o.status == status]

    def get_pending_orders(self) -> List[Order]:
        """获取所有挂单"""
        return self.get_orders_by_status(OrderStatus.PENDING)

    def cancel_order(self, order_id: str) -> bool:
        """
        取消订单
        """
        order = self.orders.get(order_id)
        if order and order.status == OrderStatus.PENDING:
            order.status = OrderStatus.CANCELLED
            self._notify_callbacks(order)
            logger.info(f"订单取消: {order_id}")
            return True
        return False

    def fill_order(
        self, order_id: str, filled_price: float, filled_volume: int, commission: float = 0.0
    ):
        """
        订单成交
        """
        order = self.orders.get(order_id)
        if order:
            order.status = OrderStatus.FILLED
            order.filled_price = filled_price
            order.filled_volume = filled_volume
            order.commission = commission
            self._notify_callbacks(order)
            logger.info(f"订单成交: {order_id} @ {filled_price}")

    def reject_order(self, order_id: str, reason: str):
        """
        拒绝订单
        """
        order = self.orders.get(order_id)
        if order:
            order.status = OrderStatus.REJECTED
            self._notify_callbacks(order)
            logger.warning(f"订单拒绝: {order_id}, 原因: {reason}")

    def register_callback(self, order_id: str, callback: callable):
        """注册订单状态回调"""
        if order_id not in self.order_callbacks:
            self.order_callbacks[order_id] = []
        self.order_callbacks[order_id].append(callback)

    def _notify_callbacks(self, order: Order):
        """触发回调"""
        if order.order_id in self.order_callbacks:
            for callback in self.order_callbacks[order.order_id]:
                try:
                    callback(order)
                except Exception as e:
                    logger.error(f"回调执行失败: {e}")

    def cleanup_expired_orders(self) -> int:
        """
        清理超时的挂单
        """
        now = datetime.now()
        expired_count = 0

        for order_id, order in list(self.orders.items()):
            if order.status == OrderStatus.PENDING:
                elapsed = (now - order.created_at).total_seconds()
                if elapsed > self.config["order_timeout_seconds"]:
                    self.cancel_order(order_id)
                    expired_count += 1

        if expired_count > 0:
            logger.info(f"清理过期订单: {expired_count} 个")

        return expired_count

    def get_order_statistics(self) -> Dict[str, Any]:
        """获取订单统计"""
        total = len(self.orders)
        filled = len([o for o in self.orders.values() if o.status == OrderStatus.FILLED])
        cancelled = len([o for o in self.orders.values() if o.status == OrderStatus.CANCELLED])
        pending = len([o for o in self.orders.values() if o.status == OrderStatus.PENDING])

        return {
            "total_orders": total,
            "filled_orders": filled,
            "cancelled_orders": cancelled,
            "pending_orders": pending,
            "fill_rate": filled / total if total > 0 else 0,
        }
