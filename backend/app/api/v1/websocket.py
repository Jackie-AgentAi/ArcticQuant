"""
WebSocket 处理器
实时推送行情和交易信号
"""

from typing import Dict, Set, Any, Optional
from dataclasses import dataclass
import json
import logging
from datetime import datetime

from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)


@dataclass
class ConnectionManager:
    """WebSocket 连接管理器"""

    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {
            "market": set(),  # 行情推送
            "signals": set(),  # AI 信号推送
            "trades": set(),  # 交易通知
            "orders": set(),  # 订单状态
        }

    async def connect(self, websocket: WebSocket, channel: str = "market"):
        """建立连接"""
        await websocket.accept()
        self.active_connections[channel].add(websocket)
        logger.info(
            f"WebSocket 连接: {channel}, 当前连接数: {len(self.active_connections[channel])}"
        )

    def disconnect(self, websocket: WebSocket, channel: str = "market"):
        """断开连接"""
        self.active_connections[channel].discard(websocket)
        logger.info(f"WebSocket 断开: {channel}")

    async def broadcast(self, channel: str, message: Dict[str, Any]):
        """广播消息到指定频道"""
        if channel not in self.active_connections:
            return

        disconnected = []
        for connection in self.active_connections[channel]:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"WebSocket 发送失败: {e}")
                disconnected.append(connection)

        # 清理断开的连接
        for conn in disconnected:
            self.disconnect(conn, channel)

    async def send_personal(self, websocket: WebSocket, message: Dict[str, Any]):
        """发送个人消息"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"WebSocket 个人发送失败: {e}")


class MarketDataPublisher:
    """
    行情数据发布器
    """

    def __init__(self, manager: ConnectionManager):
        self.manager = manager

    async def publish_price(self, code: str, price_data: Dict[str, Any]):
        """发布实时行情"""
        message = {
            "type": "price",
            "code": code,
            "data": price_data,
            "timestamp": datetime.now().isoformat(),
        }
        await self.manager.broadcast("market", message)

    async def publish_orderbook(self, code: str, bids: list, asks: list):
        """发布订单簿"""
        message = {
            "type": "orderbook",
            "code": code,
            "bids": bids,
            "asks": asks,
            "timestamp": datetime.now().isoformat(),
        }
        await self.manager.broadcast("market", message)

    async def publish_trade(self, trade_data: Dict[str, Any]):
        """发布逐笔成交"""
        message = {"type": "trade", "data": trade_data, "timestamp": datetime.now().isoformat()}
        await self.manager.broadcast("market", message)


class SignalPublisher:
    """
    AI 信号发布器
    """

    def __init__(self, manager: ConnectionManager):
        self.manager = manager

    async def publish_signal(self, signal_data: Dict[str, Any]):
        """发布 AI 信号"""
        message = {"type": "signal", "data": signal_data, "timestamp": datetime.now().isoformat()}
        await self.manager.broadcast("signals", message)

    async def publish_consensus(self, code: str, consensus: Dict[str, Any]):
        """发布共识结果"""
        message = {
            "type": "consensus",
            "code": code,
            "data": consensus,
            "timestamp": datetime.now().isoformat(),
        }
        await self.manager.broadcast("signals", message)


class TradePublisher:
    """
    交易通知发布器
    """

    def __init__(self, manager: ConnectionManager):
        self.manager = manager

    async def publish_order_update(self, order_data: Dict[str, Any]):
        """发布订单更新"""
        message = {
            "type": "order_update",
            "data": order_data,
            "timestamp": datetime.now().isoformat(),
        }
        await self.manager.broadcast("orders", message)

    async def publish_trade_notification(self, trade_data: Dict[str, Any]):
        """发布成交通知"""
        message = {"type": "trade", "data": trade_data, "timestamp": datetime.now().isoformat()}
        await self.manager.broadcast("trades", message)


# 全局实例
ws_manager = ConnectionManager()
market_publisher = MarketDataPublisher(ws_manager)
signal_publisher = SignalPublisher(ws_manager)
trade_publisher = TradePublisher(ws_manager)
