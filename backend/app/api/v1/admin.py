"""
管理API - 数据同步状态监控、告警查看等
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional, Dict, Any
from datetime import date, datetime, timedelta
from pydantic import BaseModel

from backend.app.core.database import get_async_session, AsyncSessionLocal
from backend.app.models.stock import StockInfo, DailyKline
from backend.app.core.cache import cache
from backend.services.alert_service import alert_service, AlertType
from backend.services.data_sync_service import data_sync_service
from backend.services.data_validation_service import data_validation_service

router = APIRouter()


class SyncStatusResponse(BaseModel):
    """同步状态响应"""
    last_sync_time: Optional[str]
    total_stocks: int
    latest_kline_date: Optional[str]
    sync_health: str  # healthy, warning, error
    issues: List[Dict[str, Any]]


class AlertResponse(BaseModel):
    """告警响应"""
    total: int
    alerts: List[Dict[str, Any]]


@router.get("/sync-status", response_model=SyncStatusResponse)
async def get_sync_status(session: AsyncSession = Depends(get_async_session)):
    """获取数据同步状态"""
    try:
        # 获取股票总数
        result = await session.execute(select(func.count(StockInfo.code)))
        total_stocks = result.scalar() or 0

        # 获取最新K线日期
        result = await session.execute(select(func.max(DailyKline.trade_date)))
        latest_kline_date = result.scalar()

        # 获取最后同步时间（从Redis）
        last_sync_time = await cache.get("sync:last_sync_time")

        # 检查同步健康状态
        today = date.today()
        sync_health = "healthy"
        issues = []

        if latest_kline_date:
            days_behind = (today - latest_kline_date).days
            if days_behind > 2:
                sync_health = "error"
                issues.append({
                    "type": "data_stale",
                    "message": f"数据已落后 {days_behind} 天",
                    "severity": "error",
                })
            elif days_behind > 0:
                sync_health = "warning"
                issues.append({
                    "type": "data_delay",
                    "message": f"数据延迟 {days_behind} 天",
                    "severity": "warning",
                })
        else:
            sync_health = "error"
            issues.append({
                "type": "no_data",
                "message": "没有K线数据",
                "severity": "error",
            })

        return SyncStatusResponse(
            last_sync_time=last_sync_time,
            total_stocks=total_stocks,
            latest_kline_date=latest_kline_date.isoformat() if latest_kline_date else None,
            sync_health=sync_health,
            issues=issues,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/alerts", response_model=AlertResponse)
async def get_alerts(
    alert_type: Optional[str] = Query(None, description="告警类型过滤"),
    limit: int = Query(50, ge=1, le=200),
):
    """获取告警列表"""
    try:
        if alert_type:
            alert_type_enum = AlertType(alert_type)
            alerts = await alert_service.get_alerts_by_type(alert_type_enum, limit)
        else:
            alerts = await alert_service.get_recent_alerts(limit)

        return AlertResponse(total=len(alerts), alerts=alerts)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sync/trigger")
async def trigger_sync(
    sync_type: str = Query(..., description="同步类型: full, daily, realtime, minute"),
    codes: Optional[List[str]] = Query(None, description="股票代码列表（可选）"),
):
    """手动触发数据同步"""
    try:
        from backend.tasks.data_tasks import (
            sync_market_data,
            update_daily_data,
            sync_realtime_quotes,
        )

        if sync_type == "full":
            task = sync_market_data.delay()
        elif sync_type == "daily":
            task = update_daily_data.delay()
        elif sync_type == "realtime":
            task = sync_realtime_quotes.delay(codes)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown sync type: {sync_type}")

        # 更新最后同步时间
        await cache.set("sync:last_sync_time", datetime.now().isoformat(), expire=86400)

        return {
            "status": "triggered",
            "task_id": task.id,
            "sync_type": sync_type,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/validate")
async def validate_data(
    codes: List[str] = Query(..., description="股票代码列表"),
    trade_date: Optional[date] = Query(None, description="交易日期，默认今天"),
):
    """验证数据源一致性"""
    try:
        if trade_date is None:
            trade_date = date.today()

        result = await data_validation_service.batch_validate(codes, trade_date)

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/quality-check/{code}")
async def check_data_quality(
    code: str,
    trade_date: Optional[date] = Query(None, description="交易日期，默认今天"),
    session: AsyncSession = Depends(get_async_session),
):
    """检查指定股票的数据质量"""
    try:
        from backend.services.data_quality_checker import data_quality_checker
        from sqlalchemy import and_

        if trade_date is None:
            trade_date = date.today()

        # 获取K线数据
        result = await session.execute(
            select(DailyKline)
            .where(
                and_(
                    DailyKline.code == code,
                    DailyKline.trade_date == trade_date,
                )
            )
        )
        kline = result.scalar_one_or_none()

        if not kline:
            raise HTTPException(status_code=404, detail="K线数据不存在")

        # 转换为 DataFrame
        import pandas as pd
        df = pd.DataFrame([{
            "code": kline.code,
            "trade_date": kline.trade_date,
            "open": float(kline.open) if kline.open else None,
            "high": float(kline.high) if kline.high else None,
            "low": float(kline.low) if kline.low else None,
            "close": float(kline.close) if kline.close else None,
            "volume": int(kline.volume) if kline.volume else None,
            "amount": float(kline.amount) if kline.amount else None,
            "pct_chg": float(kline.pct_chg) if kline.pct_chg else None,
        }])

        # 执行质量检查
        result = data_quality_checker.check_all(df, code)

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
