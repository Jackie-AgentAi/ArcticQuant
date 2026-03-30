"""
价格复权模块
处理前复权、后复权和复权因子计算
"""

import pandas as pd
import numpy as np
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class PriceAdjuster:
    """价格复权器"""

    @staticmethod
    def adjust_forward(df: pd.DataFrame, columns: List[str] = None) -> pd.DataFrame:
        """前复权 (保持当前价格不变，调整历史价格)"""
        if "adj_factor" not in df.columns:
            logger.warning("数据中缺少 adj_factor 列，无法进行复权")
            return df

        cols = columns or ["open", "high", "low", "close", "pre_close"]
        df_adj = df.copy()

        # 确保按日期降序排列以获取最新的复权因子
        df_adj = df_adj.sort_values(["code", "trade_date"], ascending=[True, False])

        for code, group in df_adj.groupby("code"):
            latest_adj = group["adj_factor"].iloc[0]
            # 前复权价格 = 原始价格 * (当前复权因子 / 最新复权因子)
            # 简化版：如果 adj_factor 已经是相对于上市首日的累计因子
            # 前复权价格 = 原始价格 * adj_factor / latest_adj
            for col in cols:
                if col in group.columns:
                    df_adj.loc[group.index, col] = group[col] * group["adj_factor"] / latest_adj

        return df_adj.sort_values(["code", "trade_date"])

    @staticmethod
    def adjust_backward(df: pd.DataFrame, columns: List[str] = None) -> pd.DataFrame:
        """后复权 (保持首日价格不变，调整后续价格)"""
        if "adj_factor" not in df.columns:
            return df

        cols = columns or ["open", "high", "low", "close", "pre_close"]
        df_adj = df.copy()

        # 后复权价格 = 原始价格 * adj_factor
        for col in cols:
            if col in df_adj.columns:
                df_adj[col] = df_adj[col] * df_adj["adj_factor"]

        return df_adj

    @staticmethod
    def calculate_returns(df: pd.DataFrame, period: int = 1) -> pd.Series:
        """计算收益率 (基于收盘价)"""
        return df.groupby("code")["close"].pct_change(period)
