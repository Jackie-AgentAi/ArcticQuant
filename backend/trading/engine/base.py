"""
交易引擎基类
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class OrderDirection(Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(Enum):
    PENDING = "PENDING"
    SUBMITTED = "SUBMITTED"
    PARTIAL_FILLED = "PARTIAL"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"
    FAILED = "FAILED"


class OrderType(Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"


@dataclass
class Order:
    order_id: str
    code: str
    direction: OrderDirection
    price: float
    volume: int
    order_type: OrderType = OrderType.LIMIT
    status: OrderStatus = OrderStatus.PENDING
    filled_price: float = 0.0
    filled_volume: int = 0
    commission: float = 0.0
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class Position:
    code: str
    volume: int = 0
    cost_price: float = 0.0
    market_value: float = 0.0
    profit_loss: float = 0.0
    profit_pct: float = 0.0


class TradingEngineBase(ABC):
    """
    交易引擎基类
    """

    def __init__(self, name: str, config: Optional[Dict] = None):
        self.name = name
        self.config = config or {}
        self.is_initialized = False

    @abstractmethod
    async def initialize(self) -> bool:
        """初始化引擎"""
        pass

    @abstractmethod
    async def submit_order(
        self, code: str, direction: str, price: float, volume: int, order_type: str = "LIMIT"
    ) -> Dict[str, Any]:
        """提交订单"""
        pass

    @abstractmethod
    async def cancel_order(self, order_id: str) -> Dict[str, Any]:
        """取消订单"""
        pass

    @abstractmethod
    async def get_positions(self) -> List[Dict]:
        """获取持仓"""
        pass

    @abstractmethod
    async def get_account(self) -> Dict[str, Any]:
        """获取账户信息"""
        pass

    @abstractmethod
    async def get_orders(self, status: Optional[str] = None) -> List[Dict]:
        """获取订单列表"""
        pass
