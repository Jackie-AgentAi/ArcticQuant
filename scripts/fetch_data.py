"""
数据抓取脚本
用于从 Tushare/AKShare 获取股票数据并入库

功能:
1. 获取股票列表并入库
2. 获取日K线数据并入库
3. 获取财务数据并入库
4. 获取交易日历
5. 计算因子数据

用法:
    python scripts/fetch_data.py --mode full      # 全量数据抓取
    python scripts/fetch_data.py --mode daily     # 日常增量更新
    python scripts/fetch_data.py --mode factors   # 仅计算因子
"""

import asyncio
import logging
import argparse
from datetime import datetime, date, timedelta
from typing import List, Optional
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from backend.app.config import get_settings
from backend.data.fetchers.tushare import TushareFetcher
from backend.data.fetchers.akshare import AKShareFetcher

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class DataFetcher:
    def __init__(self):
        self.settings = get_settings()
        self.tushare = TushareFetcher()
        self.akshare = AKShareFetcher()
        self._initialized = False

    async def initialize(self):
        if self._initialized:
            return
        await self.tushare.initialize()
        await self.akshare.initialize()
        self._initialized = True

    async def fetch_all_stocks(self) -> pd.DataFrame:
        await self.initialize()
        logger.info("正在获取股票列表...")

        stocks = await self.tushare.get_stock_list()
        if stocks.empty:
            logger.warning("Tushare 获取失败，尝试 AKShare...")
            stocks = await self.akshare.get_stock_list()

        logger.info(f"获取到 {len(stocks)} 只股票")
        return stocks

    async def fetch_daily_klines(
        self, codes: List[str], start_date: date, end_date: date, batch_size: int = 50
    ) -> pd.DataFrame:
        await self.initialize()
        logger.info(f"正在获取 {len(codes)} 只股票的K线数据...")

        all_data = []
        failed_codes = []

        for i in range(0, len(codes), batch_size):
            batch = codes[i : i + batch_size]
            logger.info(f"处理批次 {i // batch_size + 1}: {len(batch)} 只股票")

            for code in batch:
                try:
                    df = await self.tushare.get_daily_kline(code, start_date, end_date)
                    if not df.empty:
                        all_data.append(df)
                except Exception as e:
                    failed_codes.append(code)
                    logger.debug(f"获取 {code} 失败: {e}")

            await asyncio.sleep(0.1)  # API 限流

        if failed_codes:
            logger.warning(f"有 {len(failed_codes)} 只股票获取失败")

        if all_data:
            result = pd.concat(all_data, ignore_index=True)
            logger.info(f"共获取 {len(result)} 条K线数据")
            return result
        return pd.DataFrame()

    async def fetch_financial_data(self, codes: List[str]) -> pd.DataFrame:
        await self.initialize()
        logger.info(f"正在获取 {len(codes)} 只股票的财务数据...")

        all_data = []
        for code in codes:
            try:
                df = await self.tushare.get_financial_data(code)
                if not df.empty:
                    all_data.append(df)
            except Exception as e:
                logger.debug(f"获取 {code} 财务数据失败: {e}")

        if all_data:
            return pd.concat(all_data, ignore_index=True)
        return pd.DataFrame()

    async def fetch_trade_calendar(self, start_date: date, end_date: date) -> pd.DataFrame:
        await self.initialize()
        return await self.tushare.get_trade_calendar(start_date, end_date)


async def run_full_fetch(fetcher: DataFetcher, start_date: date, end_date: date):
    logger.info(f"=== 全量数据抓取 ({start_date} ~ {end_date}) ===")

    # 1. 获取股票列表
    stocks = await fetcher.fetch_all_stocks()
    stocks.to_csv("data/raw/stocks.csv", index=False)
    logger.info(f"股票列表已保存: {len(stocks)} 只")

    # 2. 获取交易日历
    calendar = await fetcher.fetch_trade_calendar(start_date, end_date)
    if not calendar.empty:
        calendar.to_csv("data/raw/trade_calendar.csv", index=False)
        logger.info(f"交易日历已保存: {len(calendar)} 天")

    # 3. 获取K线数据 (沪深300成分股)
    hs300_codes = stocks[stocks.get("is_hs300", False) == True]["code"].tolist()
    if not hs300_codes:
        hs300_codes = stocks["code"].head(300).tolist()

    klines = await fetcher.fetch_daily_klines(hs300_codes, start_date, end_date)
    if not klines.empty:
        klines.to_csv("data/raw/klines.csv", index=False)
        logger.info(f"K线数据已保存: {len(klines)} 条")

    # 4. 获取财务数据
    financial = await fetcher.fetch_financial_data(hs300_codes[:50])
    if not financial.empty:
        financial.to_csv("data/raw/financial.csv", index=False)
        logger.info(f"财务数据已保存: {len(financial)} 条")

    return stocks, klines


async def run_daily_update(fetcher: DataFetcher):
    logger.info("=== 日常增量更新 ===")

    end_date = date.today()
    start_date = end_date - timedelta(days=5)

    # 读取已有股票列表
    try:
        stocks = pd.read_csv("data/raw/stocks.csv")
        codes = stocks["code"].tolist()
    except FileNotFoundError:
        logger.warning("股票列表不存在，执行全量抓取")
        await run_full_fetch(fetcher, end_date - timedelta(days=365), end_date)
        return

    # 增量获取K线
    klines = await fetcher.fetch_daily_klines(codes[:100], start_date, end_date)
    if not klines.empty:
        output_file = f"data/raw/klines_{end_date.strftime('%Y%m%d')}.csv"
        klines.to_csv(output_file, index=False)
        logger.info(f"增量K线已保存: {output_file}")


async def run_factor_calculation():
    logger.info("=== 因子计算 ===")

    try:
        from backend.data.factors.technical import TechnicalFactors

        klines = pd.read_csv("data/raw/klines.csv")
        klines["trade_date"] = pd.to_datetime(klines["trade_date"])

        all_factors = []
        for code in klines["code"].unique()[:50]:
            stock_data = klines[klines["code"] == code].copy()
            if len(stock_data) < 60:
                continue

            factors_df = TechnicalFactors.add_all_indicators(stock_data)
            all_factors.append(factors_df)

        if all_factors:
            result = pd.concat(all_factors, ignore_index=True)
            result.to_csv("data/processed/factors.csv", index=False)
            logger.info(f"因子数据已保存: {len(result)} 条")

    except Exception as e:
        logger.error(f"因子计算失败: {e}")


async def main():
    parser = argparse.ArgumentParser(description="ArcticQuant 数据抓取工具")
    parser.add_argument(
        "--mode",
        choices=["full", "daily", "factors"],
        default="daily",
        help="运行模式: full=全量, daily=增量, factors=计算因子",
    )
    parser.add_argument("--days", type=int, default=365, help="全量模式下抓取的天数 (默认365天)")
    args = parser.parse_args()

    os.makedirs("data/raw", exist_ok=True)
    os.makedirs("data/processed", exist_ok=True)

    fetcher = DataFetcher()
    end_date = date.today()

    try:
        if args.mode == "full":
            start_date = end_date - timedelta(days=args.days)
            await run_full_fetch(fetcher, start_date, end_date)
        elif args.mode == "daily":
            await run_daily_update(fetcher)
        elif args.mode == "factors":
            await run_factor_calculation()

        logger.info("=== 数据处理完成 ===")

    except Exception as e:
        logger.error(f"数据抓取失败: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
