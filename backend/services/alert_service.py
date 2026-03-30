"""
告警服务
数据同步失败、数据质量异常等告警
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum

from backend.app.core.cache import cache
from backend.app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class AlertLevel(Enum):
    """告警级别"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AlertType(Enum):
    """告警类型"""
    DATA_SYNC_FAILED = "data_sync_failed"
    DATA_QUALITY_ISSUE = "data_quality_issue"
    DATA_SOURCE_DOWN = "data_source_down"
    DATA_VALIDATION_FAILED = "data_validation_failed"
    STORAGE_FULL = "storage_full"


class AlertService:
    """告警服务"""

    @staticmethod
    async def send_alert(
        alert_type: AlertType,
        level: AlertLevel,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        code: Optional[str] = None,
    ) -> bool:
        """
        发送告警

        Args:
            alert_type: 告警类型
            level: 告警级别
            message: 告警消息
            details: 详细信息
            code: 股票代码（如果有）

        Returns:
            是否发送成功
        """
        try:
            alert = {
                "type": alert_type.value,
                "level": level.value,
                "message": message,
                "details": details or {},
                "code": code,
                "timestamp": datetime.now().isoformat(),
            }

            # 存储到 Redis（保留最近100条告警）
            alert_key = f"alerts:{alert_type.value}:{datetime.now().strftime('%Y%m%d')}"
            await cache.set_json(alert_key, alert, expire=86400)  # 24小时过期

            # 添加到告警列表
            alert_list_key = "alerts:recent"
            recent_alerts = await cache.get_json(alert_list_key) or []
            recent_alerts.insert(0, alert)
            recent_alerts = recent_alerts[:100]  # 只保留最近100条
            await cache.set_json(alert_list_key, recent_alerts, expire=86400)

            # 根据级别记录日志
            if level == AlertLevel.CRITICAL:
                logger.critical(f"[告警] {message}", extra={"alert": alert})
            elif level == AlertLevel.ERROR:
                logger.error(f"[告警] {message}", extra={"alert": alert})
            elif level == AlertLevel.WARNING:
                logger.warning(f"[告警] {message}", extra={"alert": alert})
            else:
                logger.info(f"[告警] {message}", extra={"alert": alert})

            # TODO: 实现邮件/微信/短信等告警渠道
            # if level in [AlertLevel.ERROR, AlertLevel.CRITICAL]:
            #     await send_email_alert(alert)
            #     await send_wechat_alert(alert)

            return True

        except Exception as e:
            logger.error(f"发送告警失败: {e}")
            return False

    @staticmethod
    async def alert_data_sync_failed(
        task_name: str, error: str, retry_count: int = 0
    ):
        """数据同步失败告警"""
        level = AlertLevel.CRITICAL if retry_count >= 3 else AlertLevel.ERROR
        await AlertService.send_alert(
            alert_type=AlertType.DATA_SYNC_FAILED,
            level=level,
            message=f"数据同步任务失败: {task_name}",
            details={
                "task_name": task_name,
                "error": error,
                "retry_count": retry_count,
            },
        )

    @staticmethod
    async def alert_data_quality_issue(
        code: str, issue_type: str, message: str, severity: str
    ):
        """数据质量问题告警"""
        level_map = {
            "error": AlertLevel.ERROR,
            "warning": AlertLevel.WARNING,
            "good": AlertLevel.INFO,
        }
        level = level_map.get(severity.lower(), AlertLevel.WARNING)

        await AlertService.send_alert(
            alert_type=AlertType.DATA_QUALITY_ISSUE,
            level=level,
            message=f"数据质量问题: {code} - {message}",
            details={
                "issue_type": issue_type,
                "severity": severity,
            },
            code=code,
        )

    @staticmethod
    async def alert_data_validation_failed(
        code: str, trade_date: str, mismatched_fields: List[str]
    ):
        """数据验证失败告警"""
        await AlertService.send_alert(
            alert_type=AlertType.DATA_VALIDATION_FAILED,
            level=AlertLevel.WARNING,
            message=f"数据源对比不一致: {code}",
            details={
                "trade_date": trade_date,
                "mismatched_fields": mismatched_fields,
            },
            code=code,
        )

    @staticmethod
    async def get_recent_alerts(limit: int = 50) -> List[Dict[str, Any]]:
        """获取最近的告警"""
        try:
            alert_list = await cache.get_json("alerts:recent") or []
            return alert_list[:limit]
        except Exception as e:
            logger.error(f"获取告警列表失败: {e}")
            return []

    @staticmethod
    async def get_alerts_by_type(
        alert_type: AlertType, limit: int = 50
    ) -> List[Dict[str, Any]]:
        """按类型获取告警"""
        try:
            all_alerts = await AlertService.get_recent_alerts(limit * 2)
            filtered = [
                alert
                for alert in all_alerts
                if alert.get("type") == alert_type.value
            ]
            return filtered[:limit]
        except Exception as e:
            logger.error(f"获取告警失败: {e}")
            return []


# 全局实例
alert_service = AlertService()
