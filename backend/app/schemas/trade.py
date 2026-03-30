from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from enum import Enum


class OrderDirectionEnum(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderStatusEnum(str, Enum):
    PENDING = "PENDING"
    SUBMITTED = "SUBMITTED"
    PARTIAL_FILLED = "PARTIAL"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"
    FAILED = "FAILED"


class OrderCreate(BaseModel):
    code: str
    direction: OrderDirectionEnum
    price: Decimal
    volume: int
    order_type: str = "LIMIT"
    strategy_name: Optional[str] = None


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: str
    created_at: datetime
    code: str
    direction: str
    price: Decimal
    volume: int
    order_type: str
    filled_volume: int
    filled_amount: Decimal
    avg_price: Optional[Decimal] = None
    commission: Decimal
    status: str
    strategy_name: Optional[str] = None


class PositionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    volume: int
    available_volume: int
    frozen_volume: int
    cost_price: Optional[Decimal] = None
    current_price: Optional[Decimal] = None
    market_value: Optional[Decimal] = None
    profit_loss: Optional[Decimal] = None
    profit_pct: Optional[Decimal] = None
    open_date: Optional[datetime] = None
    strategy_name: Optional[str] = None


class PositionListResponse(BaseModel):
    total: int
    total_market_value: Decimal
    total_profit_loss: Decimal
    items: List[PositionResponse]


class AccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    total_asset: Decimal
    market_value: Decimal
    available_cash: Decimal
    frozen_cash: Decimal
    total_profit: Decimal
    today_profit: Decimal
    total_commission: Decimal
    trade_count: int
    win_count: int
    updated_at: datetime
