from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import logging

from .stocks import router as stocks_router
from .health import router as health_router
from .trading import router as trading_router
from .ai import router as ai_router
from .backtest import router as backtest_router
from .websocket import ws_manager
from .admin import router as admin_router

logger = logging.getLogger(__name__)

api_router = APIRouter()

# REST API 路由
api_router.include_router(stocks_router, prefix="/stocks", tags=["stocks"])
api_router.include_router(health_router, prefix="/health", tags=["health"])
api_router.include_router(trading_router, tags=["trading"])
api_router.include_router(ai_router, tags=["ai"])
api_router.include_router(backtest_router, tags=["backtest"])
api_router.include_router(admin_router, prefix="/admin", tags=["admin"])


# WebSocket 端点
@api_router.websocket("/ws/{channel}")
async def websocket_endpoint(websocket: WebSocket, channel: str):
    """
    WebSocket 连接端点

    频道 (channel):
    - market: 实时行情推送
    - signals: AI 信号推送
    - trades: 交易通知
    - orders: 订单状态更新
    """
    if channel not in ws_manager.active_connections:
        await websocket.close(code=4000)
        return

    await ws_manager.connect(websocket, channel)

    try:
        while True:
            # 接收客户端消息（心跳或订阅请求）
            data = await websocket.receive_json()

            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
            elif data.get("type") == "subscribe":
                # 处理订阅请求
                codes = data.get("codes", [])
                logger.info(f"WebSocket 订阅: {codes}")
                await websocket.send_json({"type": "subscribed", "codes": codes})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, channel)
        logger.info(f"WebSocket 断开连接: {channel}")
    except Exception as e:
        logger.error(f"WebSocket 错误: {e}")
        ws_manager.disconnect(websocket, channel)
