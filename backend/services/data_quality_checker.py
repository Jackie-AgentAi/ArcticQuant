"""
数据质量检查服务
检查价格异常、成交量异常、数据完整性等问题
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import date, datetime
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class QualityLevel(Enum):
    """数据质量等级"""
    EXCELLENT = "excellent"  # 优秀
    GOOD = "good"  # 良好
    WARNING = "warning"  # 警告
    ERROR = "error"  # 错误


@dataclass
class QualityIssue:
    """数据质量问题"""
    code: str
    trade_date: date
    issue_type: str
    severity: QualityLevel
    message: str
    value: Optional[float] = None
    expected_range: Optional[Tuple[float, float]] = None


class DataQualityChecker:
    """数据质量检查器"""

    @staticmethod
    def check_price_anomaly(
        df: pd.DataFrame, code: str, threshold_pct: float = 0.15
    ) -> List[QualityIssue]:
        """
        检查价格异常
        检测涨跌幅超过阈值的异常情况
        """
        issues = []
        if df.empty or len(df) < 2:
            return issues

        for idx, row in df.iterrows():
            trade_date = pd.to_datetime(row.get("trade_date")).date() if pd.notna(row.get("trade_date")) else None
            if not trade_date:
                continue

            pct_chg = row.get("pct_chg")
            if pd.isna(pct_chg):
                continue

            # 检查涨跌幅是否异常（超过15%）
            if abs(pct_chg) > threshold_pct * 100:
                issues.append(
                    QualityIssue(
                        code=code,
                        trade_date=trade_date,
                        issue_type="price_anomaly",
                        severity=QualityLevel.WARNING if abs(pct_chg) < 0.20 else QualityLevel.ERROR,
                        message=f"涨跌幅异常: {pct_chg:.2f}%",
                        value=pct_chg,
                        expected_range=(-threshold_pct * 100, threshold_pct * 100),
                    )
                )

            # 检查价格是否合理（开高低收的逻辑关系）
            open_price = row.get("open")
            high_price = row.get("high")
            low_price = row.get("low")
            close_price = row.get("close")

            if all(pd.notna([open_price, high_price, low_price, close_price])):
                # 检查：high >= max(open, close) 且 low <= min(open, close)
                if high_price < max(open_price, close_price) or low_price > min(open_price, close_price):
                    issues.append(
                        QualityIssue(
                            code=code,
                            trade_date=trade_date,
                            issue_type="price_logic_error",
                            severity=QualityLevel.ERROR,
                            message="价格逻辑错误：最高价或最低价不符合逻辑",
                            value=None,
                        )
                    )

                # 检查：high >= low
                if high_price < low_price:
                    issues.append(
                        QualityIssue(
                            code=code,
                            trade_date=trade_date,
                            issue_type="price_logic_error",
                            severity=QualityLevel.ERROR,
                            message="价格逻辑错误：最高价小于最低价",
                            value=None,
                        )
                    )

        return issues

    @staticmethod
    def check_volume_anomaly(
        df: pd.DataFrame, code: str, threshold_std: float = 3.0
    ) -> List[QualityIssue]:
        """
        检查成交量异常
        使用Z-score方法检测异常成交量
        """
        issues = []
        if df.empty or len(df) < 10:
            return issues

        volumes = df["volume"].dropna()
        if len(volumes) < 10:
            return issues

        # 计算Z-score
        mean_volume = volumes.mean()
        std_volume = volumes.std()

        if std_volume == 0:
            return issues

        for idx, row in df.iterrows():
            volume = row.get("volume")
            if pd.isna(volume) or volume <= 0:
                issues.append(
                    QualityIssue(
                        code=code,
                        trade_date=pd.to_datetime(row.get("trade_date")).date(),
                        issue_type="volume_missing",
                        severity=QualityLevel.ERROR,
                        message="成交量缺失或为0",
                        value=volume,
                    )
                )
                continue

            z_score = abs((volume - mean_volume) / std_volume)
            if z_score > threshold_std:
                issues.append(
                    QualityIssue(
                        code=code,
                        trade_date=pd.to_datetime(row.get("trade_date")).date(),
                        issue_type="volume_anomaly",
                        severity=QualityLevel.WARNING if z_score < 5.0 else QualityLevel.ERROR,
                        message=f"成交量异常: Z-score={z_score:.2f}, 成交量={volume:,.0f}",
                        value=volume,
                        expected_range=(mean_volume - threshold_std * std_volume, mean_volume + threshold_std * std_volume),
                    )
                )

        return issues

    @staticmethod
    def check_data_completeness(
        df: pd.DataFrame, code: str, required_fields: List[str] = None
    ) -> List[QualityIssue]:
        """
        检查数据完整性
        检查必需字段是否缺失
        """
        issues = []
        if df.empty:
            issues.append(
                QualityIssue(
                    code=code,
                    trade_date=None,
                    issue_type="data_empty",
                    severity=QualityLevel.ERROR,
                    message="数据为空",
                )
            )
            return issues

        if required_fields is None:
            required_fields = ["trade_date", "open", "high", "low", "close", "volume"]

        for idx, row in df.iterrows():
            trade_date = pd.to_datetime(row.get("trade_date")).date() if pd.notna(row.get("trade_date")) else None
            missing_fields = []

            for field in required_fields:
                if field not in row.index or pd.isna(row[field]):
                    missing_fields.append(field)

            if missing_fields:
                issues.append(
                    QualityIssue(
                        code=code,
                        trade_date=trade_date,
                        issue_type="data_incomplete",
                        severity=QualityLevel.ERROR,
                        message=f"数据不完整: 缺失字段 {', '.join(missing_fields)}",
                    )
                )

        return issues

    @staticmethod
    def check_data_consistency(
        df: pd.DataFrame, code: str, prev_df: Optional[pd.DataFrame] = None
    ) -> List[QualityIssue]:
        """
        检查数据一致性
        检查与前一日数据的连续性
        """
        issues = []
        if df.empty or len(df) < 2:
            return issues

        # 按日期排序
        df_sorted = df.sort_values("trade_date")

        for i in range(1, len(df_sorted)):
            prev_row = df_sorted.iloc[i - 1]
            curr_row = df_sorted.iloc[i]

            prev_close = prev_row.get("close")
            curr_pre_close = curr_row.get("pre_close")

            # 检查前收盘价是否一致
            if pd.notna(prev_close) and pd.notna(curr_pre_close):
                if abs(prev_close - curr_pre_close) / prev_close > 0.001:  # 允许0.1%的误差
                    issues.append(
                        QualityIssue(
                            code=code,
                            trade_date=pd.to_datetime(curr_row.get("trade_date")).date(),
                            issue_type="data_inconsistency",
                            severity=QualityLevel.WARNING,
                            message=f"前收盘价不一致: 前日收盘={prev_close:.2f}, 今日前收={curr_pre_close:.2f}",
                        )
                    )

        return issues

    @staticmethod
    def check_all(
        df: pd.DataFrame, code: str, prev_df: Optional[pd.DataFrame] = None
    ) -> Dict[str, Any]:
        """
        执行所有质量检查
        返回检查结果汇总
        """
        all_issues = []

        # 1. 数据完整性检查
        completeness_issues = DataQualityChecker.check_data_completeness(df, code)
        all_issues.extend(completeness_issues)

        if completeness_issues:
            # 如果数据不完整，跳过其他检查
            return {
                "code": code,
                "total_issues": len(all_issues),
                "issues": all_issues,
                "quality_level": QualityLevel.ERROR.value,
                "passed": False,
            }

        # 2. 价格异常检查
        price_issues = DataQualityChecker.check_price_anomaly(df, code)
        all_issues.extend(price_issues)

        # 3. 成交量异常检查
        volume_issues = DataQualityChecker.check_volume_anomaly(df, code)
        all_issues.extend(volume_issues)

        # 4. 数据一致性检查
        consistency_issues = DataQualityChecker.check_data_consistency(df, code, prev_df)
        all_issues.extend(consistency_issues)

        # 确定质量等级
        error_count = sum(1 for issue in all_issues if issue.severity == QualityLevel.ERROR)
        warning_count = sum(1 for issue in all_issues if issue.severity == QualityLevel.WARNING)

        if error_count > 0:
            quality_level = QualityLevel.ERROR
        elif warning_count > 0:
            quality_level = QualityLevel.WARNING
        elif len(all_issues) == 0:
            quality_level = QualityLevel.EXCELLENT
        else:
            quality_level = QualityLevel.GOOD

        return {
            "code": code,
            "total_issues": len(all_issues),
            "error_count": error_count,
            "warning_count": warning_count,
            "issues": [
                {
                    "trade_date": issue.trade_date.isoformat() if issue.trade_date else None,
                    "issue_type": issue.issue_type,
                    "severity": issue.severity.value,
                    "message": issue.message,
                    "value": issue.value,
                    "expected_range": issue.expected_range,
                }
                for issue in all_issues
            ],
            "quality_level": quality_level.value,
            "passed": error_count == 0,
        }


# 全局实例
data_quality_checker = DataQualityChecker()
