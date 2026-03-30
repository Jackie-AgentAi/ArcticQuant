"""
中泰证券 XTP 券商适配器
"""

from typing import Dict, List, Any, Optional
import logging

from .base import BrokerAdapterBase

logger = logging.getLogger(__name__)


class XTPAdapter(BrokerAdapterBase):
    """
    XTP (Xuan Tian Platform) 适配器

    XTP 是中泰证券开发的极速交易系统，提供 Python API。
    """

    def __init__(self, config: Optional[Dict] = None):
        super().__init__("XTP", config)
        self.config = config or {"ip": "127.0.0.1", "port": 6002, "account_id": "", "password": ""}
        self._session = None

    async def connect(self) -> bool:
        """
        连接 XTP
        """
        try:
            # XTP 使用 xtpapi Python SDK
            # from xtp import api
            # self._session = api.XTPApi.Create(self.config['ip'], self.config['port'])
            # self._session.Login(...)

            logger.info(f"XTP 适配器初始化: {self.config['ip']}:{self.config['port']}")
            self.is_connected = True
            return True
        except Exception as e:
            logger.error(f"XTP 连接失败: {e}")
            return False

    async def disconnect(self):
        """断开连接"""
        if self._session:
            # self._session.Logout()
            self._session = None
        self.is_connected = False
        logger.info("XTP 已断开连接")

    async def get_account(self) -> Dict[str, Any]:
        """
        获取账户信息
        """
        if not self.is_connected:
            return {"error": "未连接"}

        try:
            return {
                "total_asset": 1000000.0,
                "available_cash": 800000.0,
                "market_value": 200000.0,
                "frozen_cash": 0.0,
            }
        except Exception as e:
            logger.error(f"获取账户信息失败: {e}")
            return {"error": str(e)}

    async def get_positions(self) -> List[Dict]:
        """获取持仓"""
        if not self.is_connected:
            return []

        try:
            return []
        except Exception as e:
            logger.error(f"获取持仓失败: {e}")
            return []

    async def submit_order(
        self, code: str, direction: str, price: float, volume: int
    ) -> Dict[str, Any]:
        """
        提交订单
        """
        if not self.is_connected:
            return {"status": "error", "message": "未连接"}

        try:
            # XTP 下单示例
            # order = XTPOrderReq()
            # order.ticker = code
            # order.side = XTP_SIDE_BUY if direction == 'BUY' else XTP_SIDE_SELL
            # order.price = price
            # order.quantity = volume
            # order_id = self._session.InsertOrder(order)

            order_id = f"xtp_{volume}_{price}"

            logger.info(f"XTP 下单: {code} {direction} {volume}@{price}")

            return {
                "order_id": order_id,
                "status": "submitted",
                "code": code,
                "direction": direction,
                "price": price,
                "volume": volume,
            }
        except Exception as e:
            logger.error(f"下单失败: {e}")
            return {"status": "error", "message": str(e)}

    async def cancel_order(self, order_id: str) -> Dict[str, Any]:
        """取消订单"""
        try:
            # self._session.CancelOrder(int(order_id))
            logger.info(f"XTP 取消订单: {order_id}")
            return {"order_id": order_id, "status": "cancelled"}
        except Exception as e:
            logger.error(f"取消订单失败: {e}")
            return {"order_id": order_id, "status": "error", "message": str(e)}

    async def get_orders(self) -> List[Dict]:
        """获取订单状态"""
        try:
            return []
        except Exception as e:
            logger.error(f"获取订单失败: {e}")
            return []

    async def get_quote(self, code: str) -> Dict[str, Any]:
        """获取行情"""
        try:
            return {
                "code": code,
                "open": 10.0,
                "high": 10.5,
                "low": 9.8,
                "close": 10.2,
                "volume": 1000000,
            }
        except Exception as e:
            logger.error(f"获取行情失败: {e}")
            return {"code": code, "error": str(e)}

    async def subscribe_quote(self, codes: List[str]):
        """订阅行情"""
        logger.info(f"XTP 订阅行情: {codes}")
