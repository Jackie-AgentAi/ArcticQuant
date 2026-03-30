#!/usr/bin/env python3
"""
测试数据同步功能
"""

import asyncio
import sys
import os
from datetime import date, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from backend.services.data_sync_service import data_sync_service


async def test_sync():
    """测试数据同步功能"""
    print("=" * 50)
    print("测试数据同步功能")
    print("=" * 50)

    # 1. 测试同步股票列表
    print("\n1. 测试同步股票列表...")
    result = await data_sync_service.sync_stock_list()
    print(f"结果: {result}")

    # 2. 测试同步K线数据（仅测试少量股票）
    print("\n2. 测试同步K线数据（测试3只股票）...")
    test_codes = ["600519.SH", "000001.SZ", "300750.SZ"]
    result = await data_sync_service.sync_daily_kline(
        codes=test_codes,
        trade_date=date.today() - timedelta(days=1)  # 同步昨天的数据
    )
    print(f"结果: {result}")

    # 3. 测试同步实时行情
    print("\n3. 测试同步实时行情...")
    result = await data_sync_service.sync_realtime_quotes()
    print(f"结果: {result}")

    # 4. 测试同步交易日历
    print("\n4. 测试同步交易日历...")
    today = date.today()
    month_start = today.replace(day=1)
    month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
    result = await data_sync_service.sync_trade_calendar(month_start, month_end)
    print(f"结果: {result}")

    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(test_sync())
