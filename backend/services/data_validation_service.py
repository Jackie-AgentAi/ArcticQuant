"""
数据源对比验证服务
对比多个数据源的数据一致性
"""

import pandas as pd
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import date, datetime
from dataclasses import dataclass

from backend.data.fetchers.tushare import TushareFetcher
from backend.data.fetchers.akshare import AKShareFetcher
from backend.app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


@dataclass
class ValidationResult:
    """验证结果"""
    code: str
    trade_date: date
    field: str
    tushare_value: Optional[float]
    akshare_value: Optional[float]
    difference: Optional[float]
    difference_pct: Optional[float]
    match: bool
    tolerance: float = 0.01  # 1% 容差


class DataValidationService:
    """数据源对比验证服务"""

    def __init__(self):
        self.tushare = TushareFetcher(token=settings.TUSHARE_TOKEN)
        self.akshare = AKShareFetcher()
        self._initialized = False

    async def initialize(self):
        """初始化数据源"""
        if self._initialized:
            return
        await self.tushare.initialize()
        await self.akshare.initialize()
        self._initialized = True

    async def compare_daily_kline(
        self, code: str, trade_date: date, tolerance: float = 0.01
    ) -> Dict[str, Any]:
        """
        对比两个数据源的日K线数据

        Args:
            code: 股票代码
            trade_date: 交易日期
            tolerance: 容差（百分比），默认1%

        Returns:
            对比结果
        """
        try:
            await self.initialize()

            # 获取两个数据源的数据
            tushare_df = await self.tushare.get_daily_kline(
                code, trade_date, trade_date
            )
            akshare_df = await self.akshare.get_daily_kline(
                code, trade_date, trade_date
            )

            if tushare_df.empty and akshare_df.empty:
                return {
                    "code": code,
                    "trade_date": trade_date.isoformat(),
                    "status": "both_empty",
                    "match": False,
                    "message": "两个数据源都无数据",
                }

            if tushare_df.empty:
                return {
                    "code": code,
                    "trade_date": trade_date.isoformat(),
                    "status": "tushare_empty",
                    "match": False,
                    "message": "Tushare无数据",
                }

            if akshare_df.empty:
                return {
                    "code": code,
                    "trade_date": trade_date.isoformat(),
                    "status": "akshare_empty",
                    "match": False,
                    "message": "AKShare无数据",
                }

            # 对比数据
            tushare_row = tushare_df.iloc[0]
            akshare_row = akshare_df.iloc[0]

            fields_to_compare = ["open", "high", "low", "close", "volume", "amount"]
            validation_results = []
            all_match = True

            for field in fields_to_compare:
                tushare_val = tushare_row.get(field)
                akshare_val = akshare_row.get(field)

                if pd.isna(tushare_val) or pd.isna(akshare_val):
                    validation_results.append(
                        ValidationResult(
                            code=code,
                            trade_date=trade_date,
                            field=field,
                            tushare_value=float(tushare_val) if pd.notna(tushare_val) else None,
                            akshare_value=float(akshare_val) if pd.notna(akshare_val) else None,
                            difference=None,
                            difference_pct=None,
                            match=False,
                            tolerance=tolerance,
                        )
                    )
                    all_match = False
                    continue

                tushare_val = float(tushare_val)
                akshare_val = float(akshare_val)

                # 计算差异
                diff = abs(tushare_val - akshare_val)
                diff_pct = (diff / tushare_val * 100) if tushare_val != 0 else 0

                match = diff_pct <= tolerance * 100

                if not match:
                    all_match = False

                validation_results.append(
                    ValidationResult(
                        code=code,
                        trade_date=trade_date,
                        field=field,
                        tushare_value=tushare_val,
                        akshare_value=akshare_val,
                        difference=diff,
                        difference_pct=diff_pct,
                        match=match,
                        tolerance=tolerance,
                    )
                )

            return {
                "code": code,
                "trade_date": trade_date.isoformat(),
                "status": "compared",
                "match": all_match,
                "tolerance": tolerance,
                "results": [
                    {
                        "field": r.field,
                        "tushare_value": r.tushare_value,
                        "akshare_value": r.akshare_value,
                        "difference": r.difference,
                        "difference_pct": r.difference_pct,
                        "match": r.match,
                    }
                    for r in validation_results
                ],
                "summary": {
                    "total_fields": len(validation_results),
                    "matched_fields": sum(1 for r in validation_results if r.match),
                    "mismatched_fields": [
                        r.field
                        for r in validation_results
                        if not r.match
                    ],
                },
            }

        except Exception as e:
            logger.error(f"对比数据失败 {code} {trade_date}: {e}")
            return {
                "code": code,
                "trade_date": trade_date.isoformat(),
                "status": "error",
                "match": False,
                "error": str(e),
            }

    async def batch_validate(
        self, codes: List[str], trade_date: date, tolerance: float = 0.01
    ) -> Dict[str, Any]:
        """
        批量验证多只股票的数据一致性

        Returns:
            验证结果汇总
        """
        results = []
        for code in codes:
            result = await self.compare_daily_kline(code, trade_date, tolerance)
            results.append(result)

        total = len(results)
        matched = sum(1 for r in results if r.get("match", False))
        mismatched = total - matched

        return {
            "trade_date": trade_date.isoformat(),
            "total": total,
            "matched": matched,
            "mismatched": mismatched,
            "match_rate": matched / total if total > 0 else 0,
            "results": results,
        }


# 全局实例
data_validation_service = DataValidationService()
