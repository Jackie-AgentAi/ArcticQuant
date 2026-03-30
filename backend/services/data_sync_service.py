"""
数据同步服务
负责从数据源获取数据并保存到数据库
"""

import pandas as pd
import logging
import asyncio
from datetime import date, datetime, timedelta
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, delete
from sqlalchemy.dialects.postgresql import insert

from backend.app.core.database import AsyncSessionLocal
from backend.app.models.stock import StockInfo, DailyKline, FactorData, TradeCalendar, FinancialData
from backend.data.fetchers.tushare import TushareFetcher
from backend.data.fetchers.akshare import AKShareFetcher
from backend.app.config import get_settings
from backend.app.core.cache import cache
from backend.services.data_quality_checker import data_quality_checker
from backend.services.influxdb_service import influxdb_service
from backend.services.alert_service import alert_service, AlertType, AlertLevel
from backend.services.data_validation_service import data_validation_service

logger = logging.getLogger(__name__)
settings = get_settings()


class DataSyncService:
    """数据同步服务"""

    def __init__(self):
        self.tushare = TushareFetcher(token=settings.TUSHARE_TOKEN)
        self.akshare = AKShareFetcher()
        self._initialized = False

    async def initialize(self):
        """初始化数据源"""
        if self._initialized:
            return
        await self.tushare.initialize()
        await self.akshare.initialize()
        self._initialized = True

    async def sync_stock_list(self) -> Dict[str, Any]:
        """同步股票列表"""
        try:
            await self.initialize()
            logger.info("开始同步股票列表...")

            # 优先使用 Tushare，失败则使用 AKShare
            stocks_df = await self.tushare.get_stock_list()
            if stocks_df.empty:
                logger.warning("Tushare 获取失败，尝试 AKShare...")
                stocks_df = await self.akshare.get_stock_list()

            if stocks_df.empty:
                logger.error("无法获取股票列表")
                return {"status": "error", "message": "无法获取股票列表"}

            async with AsyncSessionLocal() as session:
                saved_count = 0
                updated_count = 0

                for _, row in stocks_df.iterrows():
                    try:
                        # 使用 PostgreSQL 的 ON CONFLICT 进行 upsert
                        stmt = insert(StockInfo).values(
                            code=row.get("code", ""),
                            name=row.get("name", ""),
                            market=row.get("market", ""),
                            industry=row.get("industry"),
                            sector=row.get("sector"),
                            list_date=pd.to_datetime(row.get("list_date")).date() if pd.notna(row.get("list_date")) else None,
                            status=row.get("status", "ACTIVE"),
                            is_st=row.get("is_st", False),
                            is_hs300=row.get("is_hs300", False),
                            is_zz500=row.get("is_zz500", False),
                            total_share=float(row.get("total_share")) if pd.notna(row.get("total_share")) else None,
                            float_share=float(row.get("float_share")) if pd.notna(row.get("float_share")) else None,
                        )
                        stmt = stmt.on_conflict_do_update(
                            index_elements=["code"],
                            set_=dict(
                                name=stmt.excluded.name,
                                market=stmt.excluded.market,
                                industry=stmt.excluded.industry,
                                sector=stmt.excluded.sector,
                                status=stmt.excluded.status,
                                is_st=stmt.excluded.is_st,
                                is_hs300=stmt.excluded.is_hs300,
                                is_zz500=stmt.excluded.is_zz500,
                                total_share=stmt.excluded.total_share,
                                float_share=stmt.excluded.float_share,
                            )
                        )
                        await session.execute(stmt)
                        saved_count += 1
                    except Exception as e:
                        logger.error(f"保存股票 {row.get('code')} 失败: {e}")
                        continue

                await session.commit()
                logger.info(f"股票列表同步完成: 新增/更新 {saved_count} 只")
                return {"status": "success", "count": saved_count}

        except Exception as e:
            logger.error(f"同步股票列表失败: {e}")
            return {"status": "error", "error": str(e)}

    async def sync_daily_kline(
        self, codes: Optional[List[str]] = None, trade_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """同步日K线数据"""
        try:
            await self.initialize()

            if trade_date is None:
                trade_date = date.today()

            # 如果没有指定股票代码，获取所有活跃股票
            if codes is None:
                async with AsyncSessionLocal() as session:
                    result = await session.execute(
                        select(StockInfo.code).where(StockInfo.status == "ACTIVE")
                    )
                    codes = [row[0] for row in result.fetchall()]

            logger.info(f"开始同步 {len(codes)} 只股票的日K线数据 (日期: {trade_date})...")

            # 计算开始日期（获取最近30天的数据以确保完整性）
            start_date = trade_date - timedelta(days=30)

            saved_count = 0
            failed_count = 0

            # 批量处理，每批50只股票
            batch_size = 50
            for i in range(0, len(codes), batch_size):
                batch = codes[i : i + batch_size]
                logger.info(f"处理批次 {i // batch_size + 1}: {len(batch)} 只股票")

                for code in batch:
                    try:
                        # 优先使用 Tushare
                        kline_df = await self.tushare.get_daily_kline(code, start_date, trade_date)
                        if kline_df.empty:
                            # Tushare 失败，尝试 AKShare
                            kline_df = await self.akshare.get_daily_kline(code, start_date, trade_date)

                        if kline_df.empty:
                            failed_count += 1
                            continue

                        # 数据质量检查
                        quality_result = data_quality_checker.check_all(kline_df, code)
                        if not quality_result.get("passed", True):
                            error_count = quality_result.get("error_count", 0)
                            if error_count > 0:
                                await alert_service.alert_data_quality_issue(
                                    code=code,
                                    issue_type="data_quality_error",
                                    message=f"发现 {error_count} 个数据质量问题",
                                    severity="error",
                                )
                                logger.warning(f"{code} 数据质量检查失败: {quality_result}")

                        # 保存到数据库
                        async with AsyncSessionLocal() as session:
                            for _, row in kline_df.iterrows():
                                try:
                                    stmt = insert(DailyKline).values(
                                        code=code,
                                        trade_date=pd.to_datetime(row["trade_date"]).date(),
                                        open=float(row.get("open")) if pd.notna(row.get("open")) else None,
                                        high=float(row.get("high")) if pd.notna(row.get("high")) else None,
                                        low=float(row.get("low")) if pd.notna(row.get("low")) else None,
                                        close=float(row.get("close")) if pd.notna(row.get("close")) else None,
                                        pre_close=float(row.get("pre_close")) if pd.notna(row.get("pre_close")) else None,
                                        change=float(row.get("change")) if pd.notna(row.get("change")) else None,
                                        pct_chg=float(row.get("pct_chg")) if pd.notna(row.get("pct_chg")) else None,
                                        volume=int(row.get("volume")) if pd.notna(row.get("volume")) else None,
                                        amount=float(row.get("amount")) if pd.notna(row.get("amount")) else None,
                                        turnover_rate=float(row.get("turnover_rate")) if pd.notna(row.get("turnover_rate")) else None,
                                        adj_factor=float(row.get("adj_factor", 1.0)) if pd.notna(row.get("adj_factor", 1.0)) else 1.0,
                                    )
                                    stmt = stmt.on_conflict_do_update(
                                        index_elements=["code", "trade_date"],
                                        set_=dict(
                                            open=stmt.excluded.open,
                                            high=stmt.excluded.high,
                                            low=stmt.excluded.low,
                                            close=stmt.excluded.close,
                                            pre_close=stmt.excluded.pre_close,
                                            change=stmt.excluded.change,
                                            pct_chg=stmt.excluded.pct_chg,
                                            volume=stmt.excluded.volume,
                                            amount=stmt.excluded.amount,
                                            turnover_rate=stmt.excluded.turnover_rate,
                                            adj_factor=stmt.excluded.adj_factor,
                                        )
                                    )
                                    await session.execute(stmt)
                                except Exception as e:
                                    logger.debug(f"保存 {code} {row.get('trade_date')} K线失败: {e}")
                                    continue

                            await session.commit()
                            saved_count += 1

                        # API 限流
                        await asyncio.sleep(0.1)

                    except Exception as e:
                        logger.error(f"获取 {code} K线数据失败: {e}")
                        failed_count += 1
                        continue

            logger.info(f"日K线同步完成: 成功 {saved_count}, 失败 {failed_count}")
            return {"status": "success", "saved": saved_count, "failed": failed_count}

        except Exception as e:
            logger.error(f"同步日K线数据失败: {e}")
            return {"status": "error", "error": str(e)}

    async def sync_realtime_quotes(self, codes: Optional[List[str]] = None) -> Dict[str, Any]:
        """同步实时行情（交易时间内）"""
        try:
            await self.initialize()
            logger.info("开始同步实时行情...")

            # 使用 AKShare 获取实时行情
            quotes_df = await self.akshare.get_realtime_quote(codes if codes else [])

            if quotes_df.empty:
                logger.warning("未获取到实时行情数据")
                return {"status": "error", "message": "未获取到实时行情数据"}

            # 保存到 Redis 缓存（60秒过期）
            saved_count = 0
            for _, row in quotes_df.iterrows():
                try:
                    code = row.get("code", "")
                    quote_data = {
                        "code": code,
                        "name": row.get("name", ""),
                        "price": float(row.get("price", 0)) if pd.notna(row.get("price")) else None,
                        "pct_chg": float(row.get("pct_chg", 0)) if pd.notna(row.get("pct_chg")) else None,
                        "change": float(row.get("change", 0)) if pd.notna(row.get("change")) else None,
                        "volume": int(row.get("volume", 0)) if pd.notna(row.get("volume")) else None,
                        "amount": float(row.get("amount", 0)) if pd.notna(row.get("amount")) else None,
                        "open": float(row.get("open", 0)) if pd.notna(row.get("open")) else None,
                        "high": float(row.get("high", 0)) if pd.notna(row.get("high")) else None,
                        "low": float(row.get("low", 0)) if pd.notna(row.get("low")) else None,
                        "pre_close": float(row.get("pre_close", 0)) if pd.notna(row.get("pre_close")) else None,
                        "timestamp": datetime.now().isoformat(),
                    }
                    await cache.set_stock_quote(code, quote_data, expire=60)
                    saved_count += 1
                except Exception as e:
                    logger.debug(f"保存 {row.get('code')} 实时行情失败: {e}")
                    continue

            logger.info(f"实时行情同步完成: {saved_count} 只股票")
            return {"status": "success", "count": saved_count}

        except Exception as e:
            logger.error(f"同步实时行情失败: {e}")
            return {"status": "error", "error": str(e)}

    async def sync_trade_calendar(self, start_date: date, end_date: date) -> Dict[str, Any]:
        """同步交易日历"""
        try:
            await self.initialize()
            logger.info(f"开始同步交易日历 ({start_date} ~ {end_date})...")

            calendar_df = await self.tushare.get_trade_calendar(start_date, end_date)
            if calendar_df.empty:
                logger.warning("未获取到交易日历")
                return {"status": "error", "message": "未获取到交易日历"}

            async with AsyncSessionLocal() as session:
                for _, row in calendar_df.iterrows():
                    try:
                        stmt = insert(TradeCalendar).values(
                            cal_date=pd.to_datetime(row["cal_date"]).date(),
                            is_open=bool(row.get("is_open", True)),
                            pretrade_date=pd.to_datetime(row["pretrade_date"]).date() if pd.notna(row.get("pretrade_date")) else None,
                            exchange=row.get("exchange", "SSE"),
                        )
                        stmt = stmt.on_conflict_do_update(
                            index_elements=["cal_date"],
                            set_=dict(
                                is_open=stmt.excluded.is_open,
                                pretrade_date=stmt.excluded.pretrade_date,
                            )
                        )
                        await session.execute(stmt)
                    except Exception as e:
                        logger.debug(f"保存交易日历 {row.get('cal_date')} 失败: {e}")
                        continue

                await session.commit()
                logger.info(f"交易日历同步完成: {len(calendar_df)} 天")
                return {"status": "success", "count": len(calendar_df)}

        except Exception as e:
            logger.error(f"同步交易日历失败: {e}")
            return {"status": "error", "error": str(e)}

    async def cleanup_old_data(self, days: int = 90) -> Dict[str, Any]:
        """清理过期数据"""
        try:
            cutoff_date = date.today() - timedelta(days=days)
            logger.info(f"开始清理 {days} 天前的数据 (截止日期: {cutoff_date})...")

            async with AsyncSessionLocal() as session:
                # 清理旧的K线数据
                delete_stmt = delete(DailyKline).where(DailyKline.trade_date < cutoff_date)
                result = await session.execute(delete_stmt)
                kline_count = result.rowcount

                # 清理旧的因子数据
                delete_stmt = delete(FactorData).where(FactorData.trade_date < cutoff_date)
                result = await session.execute(delete_stmt)
                factor_count = result.rowcount

                await session.commit()

            logger.info(f"数据清理完成: K线 {kline_count} 条, 因子 {factor_count} 条")
            return {
                "status": "success",
                "kline_count": kline_count,
                "factor_count": factor_count,
            }

        except Exception as e:
            logger.error(f"清理过期数据失败: {e}")
            return {"status": "error", "error": str(e)}

    async def sync_minute_kline(
        self, code: str, period: str = "1"
    ) -> Dict[str, Any]:
        """
        同步分钟K线数据到 InfluxDB
        
        Args:
            code: 股票代码
            period: 周期，"1"=1分钟, "5"=5分钟, "15"=15分钟, "30"=30分钟, "60"=60分钟
        """
        try:
            await self.initialize()
            
            # 初始化 InfluxDB
            await influxdb_service.initialize()
            if not influxdb_service.is_connected():
                logger.warning("InfluxDB 未连接，跳过分钟K线同步")
                return {"status": "skipped", "message": "InfluxDB not connected"}

            logger.info(f"开始同步 {code} 的{period}分钟K线数据...")

            # 获取分钟K线数据
            minute_df = await self.akshare.get_minute_kline(code, period=period)

            if minute_df.empty:
                logger.warning(f"未获取到 {code} 的分钟K线数据")
                return {"status": "error", "message": "No data fetched"}

            # 转换为 InfluxDB 格式并批量写入
            kline_data = []
            for _, row in minute_df.iterrows():
                kline_data.append({
                    "timestamp": row["timestamp"],
                    "open": float(row.get("open", 0)),
                    "high": float(row.get("high", 0)),
                    "low": float(row.get("low", 0)),
                    "close": float(row.get("close", 0)),
                    "volume": int(row.get("volume", 0)),
                    "amount": float(row.get("amount", 0)),
                })

            saved_count = influxdb_service.write_batch_minute_kline(code, kline_data)

            logger.info(f"分钟K线同步完成: {code}, 保存 {saved_count} 条")
            return {"status": "success", "count": saved_count}

        except Exception as e:
            logger.error(f"同步分钟K线数据失败 {code}: {e}")
            await alert_service.alert_data_sync_failed(
                task_name=f"sync_minute_kline_{code}",
                error=str(e),
            )
            return {"status": "error", "error": str(e)}

    async def validate_data_sources(
        self, codes: List[str], trade_date: date
    ) -> Dict[str, Any]:
        """
        验证多个数据源的数据一致性
        
        Args:
            codes: 股票代码列表
            trade_date: 交易日期
        """
        try:
            await self.initialize()
            logger.info(f"开始验证 {len(codes)} 只股票的数据一致性...")

            result = await data_validation_service.batch_validate(
                codes, trade_date, tolerance=0.01
            )

            # 如果有不一致的数据，发送告警
            if result.get("mismatched", 0) > 0:
                mismatched_codes = [
                    r["code"]
                    for r in result.get("results", [])
                    if not r.get("match", False)
                ]
                await alert_service.alert_data_validation_failed(
                    code=",".join(mismatched_codes[:10]),  # 最多显示10只
                    trade_date=trade_date.isoformat(),
                    mismatched_fields=result.get("mismatched_fields", []),
                )

            logger.info(f"数据验证完成: 匹配率 {result.get('match_rate', 0)*100:.2f}%")
            return result

        except Exception as e:
            logger.error(f"数据验证失败: {e}")
            return {"status": "error", "error": str(e)}


# 全局实例
data_sync_service = DataSyncService()
