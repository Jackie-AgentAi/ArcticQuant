"""
因子计算脚本
"""

import asyncio
import logging
from datetime import date, timedelta
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from backend.data.factors.technical import TechnicalFactors

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def calculate_all_factors(df: pd.DataFrame) -> pd.DataFrame:
    """
    计算所有因子
    """
    logger.info("开始计算技术因子...")

    # 添加技术指标因子
    df = TechnicalFactors.add_all_indicators(df)

    # 计算价格类因子
    df["price_to_ma5"] = df["close"] / df["MA5"] - 1
    df["price_to_ma20"] = df["close"] / df["MA20"] - 1
    df["price_to_ma60"] = df["close"] / df["MA60"] - 1

    # 计算波动率因子
    df["volatility_5d"] = df["close"].rolling(5).std()
    df["volatility_20d"] = df["close"].rolling(20).std()

    # 计算动量因子
    df["momentum_5d"] = df["close"] / df["close"].shift(5) - 1
    df["momentum_20d"] = df["close"] / df["close"].shift(20) - 1

    # 计算成交量因子
    df["volume_ma5"] = df["volume"].rolling(5).mean()
    df["volume_ratio"] = df["volume"] / df["volume_ma5"]

    # 计算换手率因子
    df["turnover_ma5"] = df["turnover_rate"].rolling(5).mean()
    df["turnover_ratio"] = df["turnover_rate"] / df["turnover_ma5"]

    logger.info(f"因子计算完成，共 {len(df.columns)} 列")

    return df


def calculate_value_factors(df: pd.DataFrame, financial_data: pd.DataFrame) -> pd.DataFrame:
    """
    计算价值因子 (需要财务数据)
    """
    # PE, PB 等因子需要财务数据
    # 这里为占位符，实际应与财务数据合并
    df["pe_ttm"] = 20.0  # 示例值
    df["pb"] = 2.0  # 示例值

    return df


def calculate_growth_factors(df: pd.DataFrame, financial_data: pd.DataFrame) -> pd.DataFrame:
    """
    计算成长因子
    """
    # 营收增长、利润增长等
    df["revenue_yoy"] = 0.15  # 示例值
    df["net_profit_yoy"] = 0.12  # 示例值

    return df


async def main():
    """主函数"""
    logger.info("开始因子计算...")

    # 读取K线数据
    klines_path = "data/raw/klines.csv"
    if not os.path.exists(klines_path):
        logger.error(f"找不到K线数据文件: {klines_path}")
        return

    df = pd.read_csv(klines_path)
    df["trade_date"] = pd.to_datetime(df["trade_date"]).dt.date

    # 计算因子
    df = calculate_all_factors(df)

    # 保存结果
    output_path = "data/processed/factors.csv"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)

    logger.info(f"因子数据已保存至 {output_path}")
    logger.info(f"数据形状: {df.shape}")
    logger.info(
        f"因子列: {[c for c in df.columns if c not in ['code', 'trade_date', 'open', 'high', 'low', 'close', 'volume', 'amount', 'turnover_rate', 'adj_factor']]}"
    )


if __name__ == "__main__":
    asyncio.run(main())
