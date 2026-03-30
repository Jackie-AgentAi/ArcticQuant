"""
数据相关的 Celery 任务
"""

import logging
import asyncio
from datetime import datetime, timedelta, date
from typing import List
from celery import shared_task

from backend.services.data_sync_service import data_sync_service
from backend.app.services.factor_service import FactorService
from backend.app.core.database import AsyncSessionLocal
from backend.app.models.stock import StockInfo, DailyKline
from backend.app.core.cache import cache
from backend.services.alert_service import alert_service, AlertType, AlertLevel
from sqlalchemy import select, and_

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def update_daily_data(self):
    """
    更新每日市场数据
    在交易日收盘后（16:00）执行，同步当日的K线数据
    """
    try:
        logger.info("Starting daily data update...")
        today = date.today()

        # 运行异步任务
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            # 1. 同步股票列表（每周一执行一次）
            if today.weekday() == 0:  # 周一
                result = loop.run_until_complete(data_sync_service.sync_stock_list())
                logger.info(f"股票列表同步: {result}")

            # 2. 同步当日K线数据
            result = loop.run_until_complete(data_sync_service.sync_daily_kline(trade_date=today))
            logger.info(f"日K线数据同步: {result}")

            # 3. 同步交易日历（提前同步下个月）
            next_month_start = (today.replace(day=1) + timedelta(days=32)).replace(day=1)
            next_month_end = (next_month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
            result = loop.run_until_complete(
                data_sync_service.sync_trade_calendar(next_month_start, next_month_end)
            )
            logger.info(f"交易日历同步: {result}")

            # 更新最后同步时间
            loop.run_until_complete(
                cache.set("sync:last_sync_time", datetime.now().isoformat(), expire=86400)
            )

            logger.info("Daily data update completed")
            return {"status": "success", "date": str(today), "kline_result": result}

        finally:
            loop.close()

    except Exception as e:
        logger.error(f"Daily data update failed: {e}")
        # 发送告警
        alert_loop = asyncio.new_event_loop()
        asyncio.set_event_loop(alert_loop)
        try:
            alert_loop.run_until_complete(
                alert_service.alert_data_sync_failed(
                    task_name="update_daily_data",
                    error=str(e),
                    retry_count=self.request.retries,
                )
            )
        finally:
            alert_loop.close()
        raise self.retry(exc=e)


@shared_task(bind=True, max_retries=2, default_retry_delay=600)
def calculate_factors(self):
    """
    计算所有股票因子
    在收盘后（16:30）执行，基于当日K线数据计算因子
    """
    try:
        logger.info("Starting factor calculation...")
        today = date.today()

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            async def calculate_all_factors():
                async with AsyncSessionLocal() as session:
                    # 获取所有活跃股票
                    result = await session.execute(
                        select(StockInfo.code).where(StockInfo.status == "ACTIVE")
                    )
                    codes = [row[0] for row in result.fetchall()]

                    calculated_count = 0
                    failed_count = 0

                    # 批量处理
                    for code in codes[:500]:  # 限制每次最多500只股票
                        try:
                            # 获取最近60天的K线数据用于计算因子
                            start_date = today - timedelta(days=60)
                            result = await session.execute(
                                select(DailyKline)
                                .where(
                                    and_(
                                        DailyKline.code == code,
                                        DailyKline.trade_date >= start_date,
                                        DailyKline.trade_date <= today,
                                    )
                                )
                                .order_by(DailyKline.trade_date)
                            )
                            klines = result.scalars().all()

                            if len(klines) < 30:  # 至少需要30天数据
                                continue

                            # 转换为 DataFrame
                            kline_data = []
                            for k in klines:
                                kline_data.append({
                                    "code": k.code,
                                    "trade_date": k.trade_date,
                                    "open": float(k.open) if k.open else None,
                                    "high": float(k.high) if k.high else None,
                                    "low": float(k.low) if k.low else None,
                                    "close": float(k.close) if k.close else None,
                                    "pre_close": float(k.pre_close) if k.pre_close else None,
                                    "change": float(k.change) if k.change else None,
                                    "pct_chg": float(k.pct_chg) if k.pct_chg else None,
                                    "volume": int(k.volume) if k.volume else None,
                                    "amount": float(k.amount) if k.amount else None,
                                    "turnover_rate": float(k.turnover_rate) if k.turnover_rate else None,
                                })

                            if not kline_data:
                                continue

                            import pandas as pd
                            df = pd.DataFrame(kline_data)

                            # 计算并保存因子
                            success = await FactorService.calculate_and_save_factors(session, code, df)
                            if success:
                                calculated_count += 1
                            else:
                                failed_count += 1

                        except Exception as e:
                            logger.error(f"计算 {code} 因子失败: {e}")
                            failed_count += 1
                            continue

                    return {"calculated": calculated_count, "failed": failed_count}

            result = loop.run_until_complete(calculate_all_factors())
            logger.info(f"Factor calculation completed: {result}")
            return {"status": "success", **result}

        finally:
            loop.close()

    except Exception as e:
        logger.error(f"Factor calculation failed: {e}")
        raise self.retry(exc=e)


@shared_task(bind=True)
def fetch_stock_news(self, code: str = "all", days: int = 7):
    """
    获取股票新闻
    code="all" 时获取所有活跃股票的新闻
    """
    try:
        logger.info(f"Fetching news for {code}...")

        # TODO: 实现新闻获取逻辑
        # from backend.data.fetchers.news import NewsFetcher
        # fetcher = NewsFetcher()
        # if code == "all":
        #     # 获取所有活跃股票的新闻
        #     news = fetcher.fetch_all_stocks_news(days)
        # else:
        #     news = fetcher.fetch_stock_news(code, days)

        logger.info(f"News fetch completed for {code}")
        return {"status": "success", "code": code, "count": 0, "message": "新闻获取功能待实现"}

    except Exception as e:
        logger.error(f"News fetch failed: {e}")
        return {"status": "error", "code": code, "error": str(e)}


@shared_task(bind=True)
def sync_minute_kline(self, code: str = None, period: str = "1"):
    """
    同步分钟K线数据到 InfluxDB
    交易时间内每1分钟执行一次
    
    Args:
        code: 股票代码，如果为None则同步所有活跃股票的前10只
        period: 周期，"1"=1分钟, "5"=5分钟, "15"=15分钟, "30"=30分钟, "60"=60分钟
    """
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            async def sync_all_minute_klines():
                # 如果没有指定股票，获取活跃股票的前10只
                if code is None:
                    async with AsyncSessionLocal() as session:
                        result = await session.execute(
                            select(StockInfo.code)
                            .where(StockInfo.status == "ACTIVE")
                            .limit(10)
                        )
                        codes = [row[0] for row in result.fetchall()]
                else:
                    codes = [code]

                total_saved = 0
                for stock_code in codes:
                    logger.info(f"Syncing minute kline for {stock_code} (period={period})...")
                    result = await data_sync_service.sync_minute_kline(stock_code, period)
                    if result.get("status") == "success":
                        total_saved += result.get("count", 0)
                    logger.info(f"Minute kline sync {stock_code}: {result}")

                logger.info(f"Minute kline sync completed: {total_saved} records saved")
                return {"status": "success", "total_saved": total_saved}

            result = loop.run_until_complete(sync_all_minute_klines())
            return result

        finally:
            loop.close()

    except Exception as e:
        logger.error(f"Minute kline sync failed: {e}")
        # 发送告警
        alert_loop = asyncio.new_event_loop()
        asyncio.set_event_loop(alert_loop)
        try:
            alert_loop.run_until_complete(
                alert_service.alert_data_sync_failed(
                    task_name="sync_minute_kline",
                    error=str(e),
                )
            )
        finally:
            alert_loop.close()
        return {"status": "error", "error": str(e)}


@shared_task(bind=True)
def sync_realtime_quotes(self, codes: list = None):
    """
    同步实时行情（交易时间内）
    在交易时间内每1-5分钟执行一次
    """
    try:
        logger.info("Syncing realtime quotes...")

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(data_sync_service.sync_realtime_quotes(codes))
            logger.info(f"Realtime quotes sync: {result}")
            return {"status": "success", **result}

        finally:
            loop.close()

    except Exception as e:
        logger.error(f"Realtime quotes sync failed: {e}")
        # 发送告警
        alert_loop = asyncio.new_event_loop()
        asyncio.set_event_loop(alert_loop)
        try:
            alert_loop.run_until_complete(
                alert_service.alert_data_sync_failed(
                    task_name="sync_realtime_quotes",
                    error=str(e),
                )
            )
        finally:
            alert_loop.close()
        return {"status": "error", "error": str(e)}


@shared_task(bind=True)
def sync_market_data(self):
    """
    同步市场数据到数据库
    全量同步，用于初始化或修复数据
    """
    try:
        logger.info("Syncing market data to database...")
        today = date.today()

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            # 1. 同步股票列表
            result1 = loop.run_until_complete(data_sync_service.sync_stock_list())
            logger.info(f"股票列表同步: {result1}")

            # 2. 同步最近30天的K线数据
            start_date = today - timedelta(days=30)
            result2 = loop.run_until_complete(
                data_sync_service.sync_daily_kline(trade_date=today)
            )
            logger.info(f"K线数据同步: {result2}")

            # 3. 同步交易日历（当前月和下个月）
            month_start = today.replace(day=1)
            next_month_start = (month_start + timedelta(days=32)).replace(day=1)
            next_month_end = (next_month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
            result3 = loop.run_until_complete(
                data_sync_service.sync_trade_calendar(month_start, next_month_end)
            )
            logger.info(f"交易日历同步: {result3}")

            # 更新最后同步时间
            loop.run_until_complete(
                cache.set("sync:last_sync_time", datetime.now().isoformat(), expire=86400)
            )

            logger.info("Market data sync completed")
            return {
                "status": "success",
                "timestamp": datetime.now().isoformat(),
                "stock_list": result1,
                "kline": result2,
                "calendar": result3,
            }

        finally:
            loop.close()

    except Exception as e:
        logger.error(f"Market data sync failed: {e}")
        # 发送告警
        alert_loop = asyncio.new_event_loop()
        asyncio.set_event_loop(alert_loop)
        try:
            alert_loop.run_until_complete(
                alert_service.alert_data_sync_failed(
                    task_name="sync_market_data",
                    error=str(e),
                )
            )
        finally:
            alert_loop.close()
        return {"status": "error", "error": str(e)}


@shared_task(bind=True)
def validate_data_sources(self, codes: List[str] = None, trade_date: date = None):
    """
    验证数据源一致性
    对比 Tushare 和 AKShare 的数据
    """
    try:
        if trade_date is None:
            trade_date = date.today()

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            async def get_codes_and_validate():
                # 如果没有指定股票，选择活跃股票的前50只进行验证
                if codes is None:
                    async with AsyncSessionLocal() as session:
                        result = await session.execute(
                            select(StockInfo.code)
                            .where(StockInfo.status == "ACTIVE")
                            .limit(50)
                        )
                        codes_list = [row[0] for row in result.fetchall()]
                else:
                    codes_list = codes

                result = await data_sync_service.validate_data_sources(codes_list, trade_date)
                return result

            result = loop.run_until_complete(get_codes_and_validate())
            logger.info(f"Data validation completed: {result}")
            return {"status": "success", **result}

        finally:
            loop.close()

    except Exception as e:
        logger.error(f"Data validation failed: {e}")
        return {"status": "error", "error": str(e)}


@shared_task(bind=True)
def cleanup_expired_data(self, days: int = 90):
    """
    清理过期数据
    默认清理90天前的数据
    """
    try:
        logger.info(f"Cleaning up data older than {days} days...")

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(data_sync_service.cleanup_old_data(days=days))
            logger.info(f"Data cleanup completed: {result}")
            return {"status": "success", **result}

        finally:
            loop.close()

    except Exception as e:
        logger.error(f"Data cleanup failed: {e}")
        return {"status": "error", "error": str(e)}
