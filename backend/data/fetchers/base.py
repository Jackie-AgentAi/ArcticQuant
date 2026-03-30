from abc import ABC, abstractmethod
from typing import Optional, List
from datetime import date
import pandas as pd
import logging

logger = logging.getLogger(__name__)


class DataFetcherBase(ABC):
    def __init__(self, name: str):
        self.name = name
        self._initialized = False

    @abstractmethod
    async def initialize(self) -> bool:
        pass

    @abstractmethod
    async def get_stock_list(self) -> pd.DataFrame:
        pass

    @abstractmethod
    async def get_daily_kline(
        self, code: str, start_date: date, end_date: date, adj: str = "qfq"
    ) -> pd.DataFrame:
        pass

    @abstractmethod
    async def get_financial_data(self, code: str, report_type: str = "annual") -> pd.DataFrame:
        pass

    async def get_batch_daily_kline(
        self, codes: List[str], start_date: date, end_date: date, adj: str = "qfq"
    ) -> pd.DataFrame:
        dfs = []
        for code in codes:
            try:
                df = await self.get_daily_kline(code, start_date, end_date, adj)
                if not df.empty:
                    dfs.append(df)
            except Exception as e:
                logger.error(f"Failed to fetch {code} kline data: {e}")

        if dfs:
            return pd.concat(dfs, ignore_index=True)
        return pd.DataFrame()

    def _standardize_code(self, code: str) -> str:
        code = code.strip()
        if len(code) == 6:
            if code.startswith(("6", "9")):
                return f"{code}.SH"
            elif code.startswith(("0", "2", "3")):
                return f"{code}.SZ"
            elif code.startswith(("4", "8")):
                return f"{code}.BJ"
        return code
