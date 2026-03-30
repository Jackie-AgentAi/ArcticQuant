"""
数据库初始化脚本
"""

import asyncio
import logging
from datetime import datetime, date
import sys
import os

# 添加 backend 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text

from backend.app.config import get_settings
from backend.app.models.base import Base

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def init_database():
    """
    初始化数据库表结构
    """
    settings = get_settings()

    # 创建异步引擎
    engine = create_async_engine(settings.postgres_url, echo=True)

    async with engine.begin() as conn:
        # 创建扩展
        await conn.execute(text('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"'))

        # 创建表
        await conn.run_sync(Base.metadata.create_all)

    logger.info("数据库表结构创建完成")


async def seed_basic_data():
    """
    初始化基础数据
    """
    settings = get_settings()
    engine = create_async_engine(settings.postgres_url)

    async with engine.begin() as conn:
        # 创建交易日历
        await conn.execute(
            text("""
            INSERT INTO trade_calendar (cal_date, is_open, pretrade_date, exchange)
            VALUES 
                ('2026-01-02', true, '2026-01-02', 'SSE'),
                ('2026-01-03', true, '2026-01-02', 'SSE'),
                ('2026-01-06', true, '2026-01-03', 'SSE')
            ON CONFLICT (cal_date) DO NOTHING
        """)
        )

        # 创建默认账户
        await conn.execute(
            text("""
            INSERT INTO account (id, total_asset, available_cash)
            VALUES (1, 1000000.00, 1000000.00)
            ON CONFLICT (id) DO UPDATE SET 
                total_asset = EXCLUDED.total_asset,
                available_cash = EXCLUDED.available_cash
        """)
        )

    logger.info("基础数据初始化完成")


async def init_all():
    """执行所有初始化"""
    logger.info("开始数据库初始化...")

    try:
        await init_database()
        await seed_basic_data()
        logger.info("数据库初始化完成!")
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(init_all())
