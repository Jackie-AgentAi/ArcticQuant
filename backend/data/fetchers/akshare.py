import akshare as ak
import pandas as pd
from datetime import date
from typing import Optional
import asyncio
import logging

from .base import DataFetcherBase

logger = logging.getLogger(__name__)


class AKShareFetcher(DataFetcherBase):
    def __init__(self):
        super().__init__("akshare")

    async def initialize(self) -> bool:
        self._initialized = True
        logger.info("AKShare initialized successfully")
        return True

    async def get_stock_list(self) -> pd.DataFrame:
        try:
            sh_df = await asyncio.to_thread(ak.stock_info_sh_name_code)
            sh_df["market"] = "SH"
            sh_df = sh_df.rename(
                columns={"证券代码": "code", "证券简称": "name", "上市日期": "list_date"}
            )

            sz_df = await asyncio.to_thread(ak.stock_info_sz_name_code)
            sz_df["market"] = "SZ"
            sz_df = sz_df.rename(
                columns={"A股代码": "code", "A股简称": "name", "A股上市日期": "list_date"}
            )

            df = pd.concat(
                [
                    sh_df[["code", "name", "market", "list_date"]],
                    sz_df[["code", "name", "market", "list_date"]],
                ],
                ignore_index=True,
            )

            df["code"] = df.apply(
                lambda x: f"{x['code']}.SH" if x["market"] == "SH" else f"{x['code']}.SZ", axis=1
            )

            df["status"] = "ACTIVE"
            df["industry"] = None

            return df

        except Exception as e:
            logger.error(f"Failed to fetch stock list: {e}")
            return pd.DataFrame()

    async def get_daily_kline(
        self, code: str, start_date: date, end_date: date, adj: str = "qfq"
    ) -> pd.DataFrame:
        try:
            symbol = code.split(".")[0]

            adjust_map = {"qfq": "qfq", "hfq": "hfq", None: ""}
            adjust = adjust_map.get(adj, "")

            df = await asyncio.to_thread(
                ak.stock_zh_a_hist,
                symbol=symbol,
                period="daily",
                start_date=start_date.strftime("%Y%m%d"),
                end_date=end_date.strftime("%Y%m%d"),
                adjust=adjust,
            )

            if df is None or df.empty:
                return pd.DataFrame()

            df = df.rename(
                columns={
                    "日期": "trade_date",
                    "开盘": "open",
                    "最高": "high",
                    "最低": "low",
                    "收盘": "close",
                    "成交量": "volume",
                    "成交额": "amount",
                    "振幅": "amplitude",
                    "涨跌幅": "pct_chg",
                    "涨跌额": "change",
                    "换手率": "turnover_rate",
                }
            )

            df["code"] = code
            df["trade_date"] = pd.to_datetime(df["trade_date"]).dt.date

            return df

        except Exception as e:
            logger.error(f"Failed to fetch {code} kline data: {e}")
            return pd.DataFrame()

    async def get_financial_data(self, code: str, report_type: str = "annual") -> pd.DataFrame:
        try:
            symbol = code.split(".")[0]

            df = await asyncio.to_thread(ak.stock_financial_abstract_ths, symbol=symbol)

            if df is None or df.empty:
                return pd.DataFrame()

            df["code"] = code
            return df

        except Exception as e:
            logger.error(f"Failed to fetch {code} financial data: {e}")
            return pd.DataFrame()

    async def get_minute_kline(
        self, code: str, period: str = "1", adjust: str = ""
    ) -> pd.DataFrame:
        """
        获取分钟K线数据
        
        Args:
            code: 股票代码
            period: 周期，可选 "1", "5", "15", "30", "60"
            adjust: 复权类型，"qfq"前复权, "hfq"后复权, ""不复权
        """
        try:
            symbol = code.split(".")[0]
            
            # AKShare 分钟K线函数（根据版本可能不同）
            # 尝试使用 stock_zh_a_hist_min_em 或 stock_intraday_em
            try:
                df = await asyncio.to_thread(
                    ak.stock_zh_a_hist_min_em,
                    symbol=symbol,
                    period=period,
                    adjust=adjust,
                )
            except AttributeError:
                # 如果函数不存在，尝试其他方法
                logger.warning(f"stock_zh_a_hist_min_em 不可用，尝试其他方法")
                # 使用实时行情数据作为替代（仅限当前时刻）
                df = await asyncio.to_thread(ak.stock_zh_a_spot_em)
                if not df.empty:
                    # 筛选指定股票
                    df = df[df["代码"] == symbol]
                    if not df.empty:
                        # 转换为K线格式
                        current_time = pd.Timestamp.now()
                        df = pd.DataFrame([{
                            "timestamp": current_time,
                            "open": df.iloc[0].get("今开", 0),
                            "high": df.iloc[0].get("最高", 0),
                            "low": df.iloc[0].get("最低", 0),
                            "close": df.iloc[0].get("最新价", 0),
                            "volume": df.iloc[0].get("成交量", 0),
                            "amount": df.iloc[0].get("成交额", 0),
                        }])
                    else:
                        return pd.DataFrame()
                else:
                    return pd.DataFrame()
            
            if df is None or df.empty:
                return pd.DataFrame()
            
            # 处理不同的列名格式
            rename_map = {
                "时间": "timestamp",
                "开盘": "open",
                "收盘": "close",
                "最高": "high",
                "最低": "low",
                "成交量": "volume",
                "成交额": "amount",
            }
            
            # 只重命名存在的列
            existing_cols = {k: v for k, v in rename_map.items() if k in df.columns}
            if existing_cols:
                df = df.rename(columns=existing_cols)
            
            # 确保有timestamp列
            if "timestamp" not in df.columns and "时间" in df.columns:
                df["timestamp"] = pd.to_datetime(df["时间"])
            elif "timestamp" in df.columns:
                df["timestamp"] = pd.to_datetime(df["timestamp"])
            else:
                df["timestamp"] = pd.Timestamp.now()
            
            df["code"] = code
            
            return df
            
        except Exception as e:
            logger.error(f"Failed to fetch {code} minute kline data: {e}")
            return pd.DataFrame()

    async def get_realtime_quote(self, codes: list[str]) -> pd.DataFrame:
        try:
            df = await asyncio.to_thread(ak.stock_zh_a_spot_em)

            if df is None or df.empty:
                return pd.DataFrame()

            df = df.rename(
                columns={
                    "代码": "code",
                    "名称": "name",
                    "最新价": "price",
                    "涨跌幅": "pct_chg",
                    "涨跌额": "change",
                    "成交量": "volume",
                    "成交额": "amount",
                    "今开": "open",
                    "最高": "high",
                    "最低": "low",
                    "昨收": "pre_close",
                }
            )

            return df

        except Exception as e:
            logger.error(f"Failed to fetch realtime quotes: {e}")
            return pd.DataFrame()
