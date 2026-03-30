"""
交易 API 路由
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from datetime import datetime
import logging

from backend.app.api.v1.deps import get_current_user
from backend.trading.engine.paper import PaperTradingEngine

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/trading", tags=["Trading"])

# 全局交易引擎实例
_trading_engine = None


def get_trading_engine():
    global _trading_engine
    if _trading_engine is None:
        _trading_engine = PaperTradingEngine()
    return _trading_engine


# ========== 请求/响应模型 ==========


class OrderRequest(BaseModel):
    """下单请求"""

    code: str
    direction: str  # BUY or SELL
    price: float
    volume: int
    order_type: str = "LIMIT"


class OrderResponse(BaseModel):
    """订单响应"""

    order_id: str
    status: str
    code: str
    direction: str
    price: float
    volume: int
    filled_price: float = 0.0
    filled_volume: int = 0


class PositionResponse(BaseModel):
    """持仓响应"""

    code: str
    volume: int
    cost_price: float
    market_value: float
    profit_loss: float
    profit_pct: float


class AccountResponse(BaseModel):
    """账户响应"""

    total_asset: float
    available_cash: float
    market_value: float
    total_profit: float
    positions_count: int


# ========== API 端点 ==========


@router.post("/order", response_model=OrderResponse)
async def submit_order(request: OrderRequest, user=Depends(get_current_user)):
    """
    提交订单
    """
    engine = get_trading_engine()

    result = await engine.submit_order(
        code=request.code,
        direction=request.direction,
        price=request.price,
        volume=request.volume,
        order_type=request.order_type,
    )

    if result.get("status") == "rejected":
        raise HTTPException(status_code=400, detail=result.get("reason"))

    return OrderResponse(
        order_id=result["order_id"],
        status=result["status"],
        code=request.code,
        direction=request.direction,
        price=request.price,
        volume=request.volume,
    )


@router.delete("/order/{order_id}")
async def cancel_order(order_id: str, user=Depends(get_current_user)):
    """
    取消订单
    """
    engine = get_trading_engine()
    result = await engine.cancel_order(order_id)
    return result


@router.get("/orders", response_model=List[OrderResponse])
async def get_orders(
    status: Optional[str] = Query(None, description="订单状态: PENDING, FILLED, CANCELLED"),
    user=Depends(get_current_user),
):
    """
    获取订单列表
    """
    engine = get_trading_engine()
    orders = await engine.get_orders(status)
    return orders


@router.get("/positions", response_model=List[PositionResponse])
async def get_positions(user=Depends(get_current_user)):
    """
    获取当前持仓
    """
    engine = get_trading_engine()
    positions = await engine.get_positions()
    return positions


@router.get("/account", response_model=AccountResponse)
async def get_account(user=Depends(get_current_user)):
    """
    获取账户信息
    """
    engine = get_trading_engine()
    account = await engine.get_account()
    return AccountResponse(**account)


@router.get("/trades")
async def get_trades(limit: int = Query(50, ge=1, le=100), user=Depends(get_current_user)):
    """
    获取成交记录
    """
    engine = get_trading_engine()
    return {"trades": engine.trades[-limit:], "total": len(engine.trades)}


@router.post("/market/scan")
async def market_scan(market_data: dict, user=Depends(get_current_user)):
    """
    执行市场扫描，处理挂单
    """
    engine = get_trading_engine()
    await engine.run_market_scan(market_data)
    return {"status": "completed"}
