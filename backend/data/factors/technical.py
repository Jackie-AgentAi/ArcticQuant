"""
技术指标因子计算
"""

import pandas as pd
import numpy as np
import talib


class TechnicalFactors:
    """
    常用技术指标因子
    """

    @staticmethod
    def add_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """
        为数据框添加各种技术指标
        """
        # 确保数据按日期排序
        df = df.sort_values("trade_date")

        # 价格和成交量
        close = df["close"].values.astype(float)
        high = df["high"].values.astype(float)
        low = df["low"].values.astype(float)
        volume = df["volume"].values.astype(float)

        # 1. 移动平均线 (MA)
        df["MA5"] = talib.SMA(close, timeperiod=5)
        df["MA10"] = talib.SMA(close, timeperiod=10)
        df["MA20"] = talib.SMA(close, timeperiod=20)
        df["MA60"] = talib.SMA(close, timeperiod=60)

        # 2. 指数移动平均线 (EMA)
        df["EMA12"] = talib.EMA(close, timeperiod=12)
        df["EMA26"] = talib.EMA(close, timeperiod=26)

        # 3. MACD
        df["MACD"], df["MACD_signal"], df["MACD_hist"] = talib.MACD(
            close, fastperiod=12, slowperiod=26, signalperiod=9
        )

        # 4. 相对强弱指标 (RSI)
        df["RSI"] = talib.RSI(close, timeperiod=14)

        # 5. 布林带 (Bollinger Bands)
        df["BB_upper"], df["BB_middle"], df["BB_lower"] = talib.BBANDS(
            close, timeperiod=20, nbdevup=2, nbdevdn=2, matype=0
        )

        # 6. 动量 (Momentum)
        df["MOM"] = talib.MOM(close, timeperiod=10)

        # 7. 威廉指标 (Williams %R)
        df["WILLR"] = talib.WILLR(high, low, close, timeperiod=14)

        # 8. 随机指标 (KDJ)
        df["K"], df["D"] = talib.STOCH(
            high,
            low,
            close,
            fastk_period=9,
            slowk_period=3,
            slowk_matype=0,
            slowd_period=3,
            slowd_matype=0,
        )
        df["J"] = 3 * df["K"] - 2 * df["D"]

        # 9. 平均趋向指标 (ADX)
        df["ADX"] = talib.ADX(high, low, close, timeperiod=14)

        # 10. 乖离率 (BIAS)
        df["BIAS5"] = (df["close"] - df["MA5"]) / df["MA5"] * 100
        df["BIAS10"] = (df["close"] - df["MA10"]) / df["MA10"] * 100
        df["BIAS20"] = (df["close"] - df["MA20"]) / df["MA20"] * 100

        return df
