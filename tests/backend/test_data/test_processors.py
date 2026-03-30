"""
数据处理器测试用例
"""

import pytest
import pandas as pd
import numpy as np
from datetime import date
from backend.data.processors.cleaner import DataCleaner
from backend.data.processors.normalizer import DataNormalizer
from backend.data.processors.adjuster import PriceAdjuster


@pytest.fixture
def sample_stock_df():
    """生成包含缺失值和异常值的模拟数据"""
    dates = pd.date_range(start="2024-01-01", periods=5)
    data = {
        "code": ["600000.SH"] * 5,
        "trade_date": dates,
        "open": [10.0, 10.1, np.nan, 10.3, 10.4],
        "high": [10.5, 10.6, 10.7, 10.8, 10.9],
        "low": [9.5, 9.6, 9.7, 9.8, 9.9],
        "close": [10.2, 10.3, 10.4, 10.5, 10.6],
        "volume": [1000, 1500, 0, 1200, 1300],
        "adj_factor": [1.0, 1.0, 1.0, 1.1, 1.1],
    }
    return pd.DataFrame(data)


class TestDataCleaner:
    def test_remove_duplicates(self):
        df = pd.DataFrame({"a": [1, 1, 2], "b": [2, 2, 3]})
        cleaned = DataCleaner.remove_duplicates(df)
        assert len(cleaned) == 2

    def test_handle_missing_values(self, sample_stock_df):
        # 测试前向填充
        cleaned = DataCleaner.handle_missing_values(sample_stock_df, strategy="forward_fill")
        assert not cleaned["open"].isnull().any()
        assert cleaned["open"].iloc[2] == 10.1

    def test_clean_stock_data(self, sample_stock_df):
        # 测试整体清洗流程 (会移除 volume=0 的行)
        cleaned = DataCleaner.clean_stock_data(sample_stock_df)
        assert len(cleaned) == 4
        assert not cleaned.isnull().any().any()


class TestDataNormalizer:
    def test_zscore_normalization(self):
        df = pd.DataFrame({"val": [1, 2, 3, 4, 5]})
        normalizer = DataNormalizer(method="zscore")
        normed = normalizer.fit_transform(df, ["val"])
        assert np.isclose(normed["val"].mean(), 0)
        assert np.isclose(normed["val"].std(), 1, atol=0.1)

    def test_minmax_normalization(self):
        df = pd.DataFrame({"val": [1, 2, 3, 4, 5]})
        normalizer = DataNormalizer(method="minmax")
        normed = normalizer.fit_transform(df, ["val"])
        assert normed["val"].min() == 0
        assert normed["val"].max() == 1

    def test_cross_section_normalize(self):
        df = pd.DataFrame(
            {
                "trade_date": ["2024-01-01", "2024-01-01", "2024-01-02", "2024-01-02"],
                "val": [10, 20, 100, 200],
            }
        )
        normed = DataNormalizer.cross_section_normalize(df, ["val"])
        # 同一日期均值应为0
        assert np.isclose(normed[normed["trade_date"] == "2024-01-01"]["val"].mean(), 0)
        assert np.isclose(normed[normed["trade_date"] == "2024-01-02"]["val"].mean(), 0)


class TestPriceAdjuster:
    def test_adjust_forward(self, sample_stock_df):
        # 模拟除权：第4天因子变为1.1
        # 前复权：第1-3天的价格应除以 (1.1 / 1.0)
        adjusted = PriceAdjuster.adjust_forward(sample_stock_df)

        # 最后一天价格应保持不变
        assert np.isclose(adjusted["close"].iloc[-1], 10.6)
        # 第一天价格应被调整
        original_price = 10.2
        expected_price = original_price * (1.0 / 1.1)
        assert np.isclose(adjusted["close"].iloc[0], expected_price)

    def test_calculate_returns(self, sample_stock_df):
        returns = PriceAdjuster.calculate_returns(sample_stock_df)
        assert len(returns) == 5
        assert pd.isna(returns.iloc[0])
        assert returns.iloc[1] == (10.3 / 10.2) - 1
