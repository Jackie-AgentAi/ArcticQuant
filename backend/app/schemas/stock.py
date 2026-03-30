from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal


class StockInfoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    name: str
    market: str
    industry: Optional[str] = None
    sector: Optional[str] = None
    list_date: Optional[date] = None
    status: str
    is_st: bool = False
    is_hs300: bool = False
    is_zz500: bool = False


class StockListResponse(BaseModel):
    total: int
    items: List[StockInfoResponse]


class DailyKlineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    trade_date: date
    open: Optional[Decimal] = None
    high: Optional[Decimal] = None
    low: Optional[Decimal] = None
    close: Optional[Decimal] = None
    pre_close: Optional[Decimal] = None
    change: Optional[Decimal] = None
    pct_chg: Optional[Decimal] = None
    volume: Optional[Decimal] = None
    amount: Optional[Decimal] = None
    turnover_rate: Optional[Decimal] = None


class KlineListResponse(BaseModel):
    code: str
    total: int
    items: List[DailyKlineResponse]


class FactorDataResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    trade_date: date
    factor_name: str
    factor_value: Optional[Decimal] = None
    factor_rank: Optional[Decimal] = None
