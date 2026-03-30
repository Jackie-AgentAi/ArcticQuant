"""
数据清洗模块
处理缺失值、异常值和重复数据
"""

import pandas as pd
import numpy as np
from typing import List, Union, Optional
import logging

logger = logging.getLogger(__name__)


class DataCleaner:
    """数据清洗器"""

    @staticmethod
    def remove_duplicates(df: pd.DataFrame, subset: Optional[List[str]] = None) -> pd.DataFrame:
        """移除重复行"""
        before = len(df)
        df = df.drop_duplicates(subset=subset)
        after = len(df)
        if before > after:
            logger.info(f"移除了 {before - after} 条重复记录")
        return df

    @staticmethod
    def handle_missing_values(
        df: pd.DataFrame, strategy: str = "forward_fill", columns: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """处理缺失值"""
        cols = columns or df.columns

        if strategy == "forward_fill":
            df[cols] = df[cols].ffill()
        elif strategy == "backward_fill":
            df[cols] = df[cols].bfill()
        elif strategy == "mean":
            df[cols] = df[cols].fillna(df[cols].mean())
        elif strategy == "median":
            df[cols] = df[cols].fillna(df[cols].median())
        elif strategy == "drop":
            df = df.dropna(subset=cols)

        return df

    @staticmethod
    def handle_outliers(
        df: pd.DataFrame, columns: List[str], method: str = "zscore", threshold: float = 3.0
    ) -> pd.DataFrame:
        """处理异常值 (缩尾或截断)"""
        df_clean = df.copy()

        for col in columns:
            if method == "zscore":
                mean = df[col].mean()
                std = df[col].std()
                z_scores = (df[col] - mean) / std
                df_clean[col] = df[col].mask(
                    z_scores.abs() > threshold, mean + np.sign(z_scores) * threshold * std
                )
            elif method == "iqr":
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                df_clean[col] = df[col].clip(lower_bound, upper_bound)

        return df_clean

    @staticmethod
    def clean_stock_data(df: pd.DataFrame) -> pd.DataFrame:
        """清洗股票K线数据的通用流程"""
        if df.empty:
            return df

        # 1. 移除重复
        df = DataCleaner.remove_duplicates(df, subset=["code", "trade_date"])

        # 2. 排序
        df = df.sort_values(["code", "trade_date"])

        # 3. 处理缺失值 (价格类通常用前向填充)
        price_cols = ["open", "high", "low", "close", "pre_close"]
        df = DataCleaner.handle_missing_values(df, strategy="forward_fill", columns=price_cols)

        # 4. 处理成交量为0的情况 (停牌)
        df = df[df["volume"] > 0]

        return df
