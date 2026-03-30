"""
因子服务，负责因子计算与存储管理
"""

import pandas as pd
import logging
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date

from backend.data.factors.technical import TechnicalFactors
from backend.app.models.stock import FactorData

logger = logging.getLogger(__name__)


class FactorService:
    """
    因子业务逻辑服务
    """

    @staticmethod
    async def calculate_and_save_factors(db: AsyncSession, code: str, df: pd.DataFrame) -> bool:
        """
        为指定股票计算所有因子并保存到数据库
        """
        try:
            # 1. 计算技术因子
            df_with_factors = TechnicalFactors.add_all_indicators(df)

            # 2. 准备保存数据
            # 这里只保存最近的一条，或者根据需要保存历史
            latest = df_with_factors.iloc[-1]
            trade_date = latest["trade_date"]

            # 排除非因子列
            exclude_cols = {
                "code",
                "trade_date",
                "open",
                "high",
                "low",
                "close",
                "pre_close",
                "change",
                "pct_chg",
                "volume",
                "amount",
                "turnover_rate",
                "adj_factor",
            }

            factor_records = []
            for col in df_with_factors.columns:
                if col not in exclude_cols:
                    val = latest[col]
                    if pd.isna(val):
                        continue

                    record = FactorData(
                        code=code, trade_date=trade_date, factor_name=col, factor_value=float(val)
                    )
                    factor_records.append(record)

            # 3. 批量保存
            if factor_records:
                db.add_all(factor_records)
                await db.commit()
                logger.info(f"股票 {code} 在 {trade_date} 的因子保存成功")

            return True
        except Exception as e:
            logger.error(f"因子计算或保存失败 {code}: {e}")
            await db.rollback()
            return False

    @staticmethod
    async def get_factors(
        db: AsyncSession,
        code: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> pd.DataFrame:
        """
        从数据库获取因子数据
        """
        from sqlalchemy import select, and_
        from backend.app.core.cache import cache

        if start_date is None and end_date is None:
            cached_data = await cache.get_stock_factors(code)
            if cached_data:
                return pd.DataFrame(cached_data)

        query = select(FactorData).where(FactorData.code == code)
        if start_date:
            query = query.where(FactorData.trade_date >= start_date)
        if end_date:
            query = query.where(FactorData.trade_date <= end_date)

        query = query.order_by(FactorData.trade_date.desc())

        result = await db.execute(query)
        factors = result.scalars().all()

        if not factors:
            return pd.DataFrame()

        data = []
        for f in factors:
            data.append(
                {
                    "code": f.code,
                    "trade_date": f.trade_date,
                    "factor_name": f.factor_name,
                    "factor_value": float(f.factor_value) if f.factor_value else None,
                }
            )

        df = pd.DataFrame(data)
        df_pivot = df.pivot(
            index=["code", "trade_date"], columns="factor_name", values="factor_value"
        ).reset_index()

        if start_date is None and end_date is None:
            await cache.set_stock_factors(code, df_pivot.to_dict(orient="records"))

        return df_pivot
