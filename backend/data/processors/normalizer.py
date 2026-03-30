"""
数据标准化模块
提供多种特征缩放和标准化方法
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
from typing import List, Optional, Union
import logging

logger = logging.getLogger(__name__)


class DataNormalizer:
    """数据标准化器"""

    def __init__(self, method: str = "zscore"):
        self.method = method
        if method == "zscore":
            self.scaler = StandardScaler()
        elif method == "minmax":
            self.scaler = MinMaxScaler()
        elif method == "robust":
            self.scaler = RobustScaler()
        else:
            raise ValueError(f"不支持的标准化方法: {method}")

    def fit(self, df: pd.DataFrame, columns: List[str]):
        """训练标准化器"""
        self.scaler.fit(df[columns])
        return self

    def transform(self, df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
        """应用标准化变换"""
        df_norm = df.copy()
        df_norm[columns] = self.scaler.transform(df[columns])
        return df_norm

    def fit_transform(self, df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
        """训练并应用标准化"""
        df_norm = df.copy()
        df_norm[columns] = self.scaler.fit_transform(df[columns])
        return df_norm

    @staticmethod
    def cross_section_normalize(
        df: pd.DataFrame, columns: List[str], group_by: str = "trade_date"
    ) -> pd.DataFrame:
        """截面标准化 (通常用于多因子选股)"""
        df_norm = df.copy()

        def _normalize(group):
            for col in columns:
                mean = group[col].mean()
                std = group[col].std()
                if std > 0:
                    group[col] = (group[col] - mean) / std
                else:
                    group[col] = 0
            return group

        return df_norm.groupby(group_by, group_keys=False).apply(_normalize)

    @staticmethod
    def winsorize(df: pd.DataFrame, columns: List[str], pct: float = 0.01) -> pd.DataFrame:
        """缩尾处理"""
        df_win = df.copy()
        for col in columns:
            lower = df[col].quantile(pct)
            upper = df[col].quantile(1 - pct)
            df_win[col] = df[col].clip(lower, upper)
        return df_win
