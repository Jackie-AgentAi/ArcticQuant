import tushare as ts
import pandas as pd
from datetime import date
from typing import Optional
import asyncio
import logging

from .base import DataFetcherBase

logger = logging.getLogger(__name__)


class TushareFetcher(DataFetcherBase):
    def __init__(self, token: Optional[str] = None):
        super().__init__("tushare")
        self._token = token
        self._api = None

    async def initialize(self) -> bool:
        try:
            if not self._token:
                logger.warning("Tushare token not configured")
                return False

            ts.set_token(self._token)
            self._api = ts.pro_api()
            self._initialized = True
            logger.info("Tushare initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Tushare initialization failed: {e}")
            return False

    async def get_stock_list(self) -> pd.DataFrame:
        if not self._initialized:
            await self.initialize()

        try:
            df = await asyncio.to_thread(
                self._api.stock_basic,
                exchange="",
                list_status="L",
                fields="ts_code,symbol,name,area,industry,market,list_date,is_hs",
            )

            df = df.rename(
                columns={
                    "ts_code": "code",
                    "symbol": "symbol",
                    "name": "name",
                    "industry": "industry",
                    "market": "market",
                    "list_date": "list_date",
                }
            )

            df["market"] = df["code"].apply(
                lambda x: "SH" if x.endswith(".SH") else ("SZ" if x.endswith(".SZ") else "BJ")
            )

            df["list_date"] = pd.to_datetime(df["list_date"]).dt.date
            df["status"] = "ACTIVE"

            return df

        except Exception as e:
            logger.error(f"Failed to fetch stock list: {e}")
            return pd.DataFrame()

    async def get_daily_kline(
        self, code: str, start_date: date, end_date: date, adj: str = "qfq"
    ) -> pd.DataFrame:
        if not self._initialized:
            await self.initialize()

        try:
            start_str = start_date.strftime("%Y%m%d")
            end_str = end_date.strftime("%Y%m%d")

            if adj in ("qfq", "hfq"):
                df = await asyncio.to_thread(
                    ts.pro_bar,
                    ts_code=code,
                    start_date=start_str,
                    end_date=end_str,
                    adj=adj,
                    factors=["tor", "vr"],
                )
            else:
                df = await asyncio.to_thread(
                    self._api.daily, ts_code=code, start_date=start_str, end_date=end_str
                )

            if df is None or df.empty:
                return pd.DataFrame()

            df = df.rename(
                columns={
                    "ts_code": "code",
                    "trade_date": "trade_date",
                    "pre_close": "pre_close",
                    "change": "change",
                    "pct_chg": "pct_chg",
                    "vol": "volume",
                    "amount": "amount",
                    "turnover_rate": "turnover_rate",
                }
            )

            df["trade_date"] = pd.to_datetime(df["trade_date"]).dt.date
            df = df.sort_values("trade_date")

            return df

        except Exception as e:
            logger.error(f"Failed to fetch {code} kline data: {e}")
            return pd.DataFrame()

    async def get_financial_data(self, code: str, report_type: str = "annual") -> pd.DataFrame:
        if not self._initialized:
            await self.initialize()

        try:
            income = await asyncio.to_thread(
                self._api.income,
                ts_code=code,
                fields="ts_code,end_date,revenue,n_income,gross_margin",
            )

            balance = await asyncio.to_thread(
                self._api.balancesheet,
                ts_code=code,
                fields="ts_code,end_date,total_assets,total_liab,total_hldr_eqy_inc_min_int",
            )

            indicator = await asyncio.to_thread(
                self._api.fina_indicator,
                ts_code=code,
                fields="ts_code,end_date,roe,roa,grossprofit_margin,netprofit_margin,"
                "assets_turn,debt_to_assets,revenue_yoy,net_profit_yoy",
            )

            df = income.merge(balance, on=["ts_code", "end_date"], how="outer")
            df = df.merge(indicator, on=["ts_code", "end_date"], how="outer")

            df = df.rename(
                columns={
                    "ts_code": "code",
                    "end_date": "report_period",
                    "n_income": "net_profit",
                    "total_hldr_eqy_inc_min_int": "total_equity",
                    "grossprofit_margin": "gross_margin",
                    "netprofit_margin": "net_margin",
                    "assets_turn": "asset_turnover",
                    "debt_to_assets": "debt_ratio",
                }
            )

            df["report_period"] = pd.to_datetime(df["report_period"]).dt.date

            return df

        except Exception as e:
            logger.error(f"Failed to fetch {code} financial data: {e}")
            return pd.DataFrame()

    async def get_trade_calendar(
        self, start_date: date, end_date: date, exchange: str = "SSE"
    ) -> pd.DataFrame:
        if not self._initialized:
            await self.initialize()

        try:
            df = await asyncio.to_thread(
                self._api.trade_cal,
                exchange=exchange,
                start_date=start_date.strftime("%Y%m%d"),
                end_date=end_date.strftime("%Y%m%d"),
                fields="cal_date,is_open,pretrade_date",
            )

            df["cal_date"] = pd.to_datetime(df["cal_date"]).dt.date
            df["pretrade_date"] = pd.to_datetime(df["pretrade_date"]).dt.date
            df["is_open"] = df["is_open"] == 1

            return df

        except Exception as e:
            logger.error(f"Failed to fetch trade calendar: {e}")
            return pd.DataFrame()
