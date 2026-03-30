"""
券商适配器基类
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)


class BrokerAdapterBase(ABC):
    """
    券商适配器基类
    定义实盘交易的统一接口
    """

    def __init__(self, name: str, config: Optional[Dict] = None):
        self.name = name
        self.config = config or {}
        self.is_connected = False

    @abstractmethod
    async def connect(self) -> bool:
        """连接交易账号"""
        pass

    @abstractmethod
    async def disconnect(self):
        """断开连接"""
        pass

    @abstractmethod
    async def get_account(self) -> Dict[str, Any]:
        """获取账户信息"""
        pass

    @abstractmethod
    async def get_positions(self) -> List[Dict]:
        """获取持仓"""
        pass

    @abstractmethod
    async def submit_order(
        self, code: str, direction: str, price: float, volume: int
    ) -> Dict[str, Any]:
        """提交订单"""
        pass

    @abstractmethod
    async def cancel_order(self, order_id: str) -> Dict[str, Any]:
        """取消订单"""
        pass

    @abstractmethod
    async def get_orders(self) -> List[Dict]:
        """获取订单状态"""
        pass

    @abstractmethod
    async def get_quote(self, code: str) -> Dict[str, Any]:
        """获取行情"""
        pass

    @abstractmethod
    async def subscribe_quote(self, codes: List[str]):
        """订阅行情"""
        pass
