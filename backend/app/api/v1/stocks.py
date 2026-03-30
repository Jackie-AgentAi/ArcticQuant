"""
股票数据 API 路由
提供股票基本信息、K线数据、因子数据查询
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from typing import List, Optional, Dict, Any
from datetime import date
from pydantic import BaseModel
import logging

from backend.app.core.database import get_async_session
from backend.app.models import StockInfo, DailyKline
from backend.app.models.stock import FactorData
from backend.app.schemas.stock import (
    StockInfoResponse,
    StockListResponse,
    DailyKlineResponse,
    KlineListResponse,
    FactorDataResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter()


# ========== 额外的响应模型 ==========


class FactorListResponse(BaseModel):
    code: str
    total: int
    items: List[FactorDataResponse]


class StockFactorSummary(BaseModel):
    """股票因子综合评分"""

    code: str
    trade_date: date
    factor_scores: Dict[str, float]
    overall_rank: Optional[float] = None


@router.get("/", response_model=StockListResponse)
async def get_stock_list(
    market: Optional[str] = Query(None, description="Market filter: SH, SZ, BJ"),
    industry: Optional[str] = Query(None, description="Industry filter"),
    status: str = Query("ACTIVE", description="Stock status"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_async_session),
):
    query = select(StockInfo).where(StockInfo.status == status)

    if market:
        query = query.where(StockInfo.market == market)
    if industry:
        query = query.where(StockInfo.industry == industry)

    query = query.offset(offset).limit(limit)
    result = await session.execute(query)
    stocks = result.scalars().all()

    return StockListResponse(
        total=len(stocks), items=[StockInfoResponse.model_validate(s) for s in stocks]
    )


@router.get("/{code}", response_model=StockInfoResponse)
async def get_stock_info(code: str, session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(select(StockInfo).where(StockInfo.code == code))
    stock = result.scalar_one_or_none()

    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")

    return StockInfoResponse.model_validate(stock)


@router.get("/{code}/kline", response_model=KlineListResponse)
async def get_stock_kline(
    code: str,
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    limit: int = Query(250, ge=1, le=1000),
    session: AsyncSession = Depends(get_async_session),
):
    """获取股票日K线数据"""
    query = select(DailyKline).where(DailyKline.code == code)

    if start_date:
        query = query.where(DailyKline.trade_date >= start_date)
    if end_date:
        query = query.where(DailyKline.trade_date <= end_date)

    query = query.order_by(DailyKline.trade_date.desc()).limit(limit)
    result = await session.execute(query)
    klines = result.scalars().all()

    return KlineListResponse(
        code=code, total=len(klines), items=[DailyKlineResponse.model_validate(k) for k in klines]
    )


@router.get("/{code}/factors", response_model=FactorListResponse)
async def get_stock_factors(
    code: str,
    trade_date: Optional[date] = Query(None, description="查询日期，不指定则返回最新"),
    factor_names: Optional[List[str]] = Query(None, description="因子名称列表"),
    limit: int = Query(100, ge=1, le=500),
    session: AsyncSession = Depends(get_async_session),
):
    """
    获取股票因子数据

    - code: 股票代码
    - trade_date: 交易日期 (可选，默认最新)
    - factor_names: 过滤特定因子 (可选)
    """
    query = select(FactorData).where(FactorData.code == code)

    if trade_date:
        query = query.where(FactorData.trade_date == trade_date)

    if factor_names:
        query = query.where(FactorData.factor_name.in_(factor_names))

    query = query.order_by(FactorData.trade_date.desc()).limit(limit)
    result = await session.execute(query)
    factors = result.scalars().all()

    return FactorListResponse(
        code=code, total=len(factors), items=[FactorDataResponse.model_validate(f) for f in factors]
    )


@router.get("/{code}/factor-summary", response_model=StockFactorSummary)
async def get_stock_factor_summary(
    code: str,
    trade_date: Optional[date] = Query(None),
    session: AsyncSession = Depends(get_async_session),
):
    """
    获取股票因子综合评分
    返回最新日期的所有因子及综合排名
    """
    # 获取最新日期
    if trade_date is None:
        date_query = select(func.max(FactorData.trade_date)).where(FactorData.code == code)
        result = await session.execute(date_query)
        trade_date = result.scalar()

        if trade_date is None:
            raise HTTPException(status_code=404, detail="没有因子数据")

    # 获取该日期的所有因子
    query = select(FactorData).where(
        and_(FactorData.code == code, FactorData.trade_date == trade_date)
    )
    result = await session.execute(query)
    factors = result.scalars().all()

    if not factors:
        raise HTTPException(status_code=404, detail="指定日期没有因子数据")

    # 构建因子评分字典
    factor_scores = {}
    total_rank = 0.0
    count = 0

    for f in factors:
        if f.factor_value is not None:
            factor_scores[f.factor_name] = float(f.factor_value)
        if f.factor_rank is not None:
            total_rank += float(f.factor_rank)
            count += 1

    overall_rank = total_rank / count if count > 0 else None

    return StockFactorSummary(
        code=code, trade_date=trade_date, factor_scores=factor_scores, overall_rank=overall_rank
    )


@router.get("/ranking")
async def get_stock_ranking(
    factor_name: str = Query(..., description="排名依据的因子名称"),
    trade_date: Optional[date] = Query(None),
    market: Optional[str] = Query(None, description="市场过滤: SH, SZ"),
    top_n: int = Query(50, ge=1, le=200),
    session: AsyncSession = Depends(get_async_session),
):
    """
    获取股票因子排名榜

    根据指定因子对股票进行排名
    """
    # 获取最新日期
    if trade_date is None:
        date_query = select(func.max(FactorData.trade_date)).where(
            FactorData.factor_name == factor_name
        )
        result = await session.execute(date_query)
        trade_date = result.scalar()

    if trade_date is None:
        return {"error": "没有数据", "items": []}

    # 查询因子排名
    query = (
        select(FactorData, StockInfo)
        .join(StockInfo, FactorData.code == StockInfo.code)
        .where(
            and_(
                FactorData.factor_name == factor_name,
                FactorData.trade_date == trade_date,
                StockInfo.status == "ACTIVE",
            )
        )
    )

    if market:
        query = query.where(StockInfo.market == market)

    query = query.order_by(FactorData.factor_rank.asc()).limit(top_n)

    result = await session.execute(query)
    rows = result.all()

    items = []
    for factor, stock in rows:
        items.append(
            {
                "rank": len(items) + 1,
                "code": factor.code,
                "name": stock.name,
                "market": stock.market,
                "industry": stock.industry,
                "factor_value": float(factor.factor_value) if factor.factor_value else None,
                "factor_rank": float(factor.factor_rank) if factor.factor_rank else None,
            }
        )

    return {
        "factor_name": factor_name,
        "trade_date": trade_date.isoformat(),
        "total": len(items),
        "items": items,
    }
