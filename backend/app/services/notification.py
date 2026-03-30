"""
通知服务模块
支持邮件、企业微信、钉钉等多渠道通知
"""

import logging
import smtplib
import httpx
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any, List, Optional
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum

from backend.app.config import get_settings

logger = logging.getLogger(__name__)


class NotificationType(Enum):
    SIGNAL = "signal"
    TRADE = "trade"
    RISK = "risk"
    SYSTEM = "system"
    DAILY_REPORT = "daily_report"


@dataclass
class Notification:
    type: NotificationType
    title: str
    content: str
    data: Optional[Dict[str, Any]] = None
    priority: str = "normal"  # low, normal, high, urgent


class NotificationChannel(ABC):
    @abstractmethod
    async def send(self, notification: Notification) -> bool:
        pass

    @abstractmethod
    def is_configured(self) -> bool:
        pass


class EmailChannel(NotificationChannel):
    def __init__(self, config: Optional[Dict] = None):
        settings = get_settings()
        self.config = config or {
            "smtp_host": getattr(settings, "SMTP_HOST", "smtp.qq.com"),
            "smtp_port": getattr(settings, "SMTP_PORT", 465),
            "smtp_user": getattr(settings, "SMTP_USER", ""),
            "smtp_password": getattr(settings, "SMTP_PASSWORD", ""),
            "from_email": getattr(settings, "FROM_EMAIL", ""),
            "to_emails": getattr(settings, "NOTIFICATION_EMAILS", "").split(","),
        }

    def is_configured(self) -> bool:
        return bool(self.config.get("smtp_user") and self.config.get("smtp_password"))

    async def send(self, notification: Notification) -> bool:
        if not self.is_configured():
            logger.warning("Email channel not configured")
            return False

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = f"[ArcticQuant] {notification.title}"
            msg["From"] = self.config["from_email"] or self.config["smtp_user"]
            msg["To"] = ", ".join(self.config["to_emails"])

            html_content = self._build_html_email(notification)
            msg.attach(MIMEText(notification.content, "plain", "utf-8"))
            msg.attach(MIMEText(html_content, "html", "utf-8"))

            with smtplib.SMTP_SSL(self.config["smtp_host"], self.config["smtp_port"]) as server:
                server.login(self.config["smtp_user"], self.config["smtp_password"])
                server.sendmail(
                    self.config["from_email"] or self.config["smtp_user"],
                    self.config["to_emails"],
                    msg.as_string(),
                )

            logger.info(f"Email sent: {notification.title}")
            return True

        except Exception as e:
            logger.error(f"Email send failed: {e}")
            return False

    def _build_html_email(self, notification: Notification) -> str:
        priority_colors = {
            "low": "#6c757d",
            "normal": "#17a2b8",
            "high": "#ffc107",
            "urgent": "#dc3545",
        }
        color = priority_colors.get(notification.priority, "#17a2b8")

        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: -apple-system, BlinkMacSystemFont, sans-serif; padding: 20px; background: #f5f5f5; }}
                .container {{ max-width: 600px; margin: 0 auto; background: white; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
                .header {{ background: {color}; color: white; padding: 20px; }}
                .header h1 {{ margin: 0; font-size: 20px; }}
                .header .type {{ opacity: 0.8; font-size: 12px; text-transform: uppercase; }}
                .content {{ padding: 20px; }}
                .content p {{ margin: 0 0 12px; line-height: 1.6; color: #333; }}
                .data {{ background: #f8f9fa; padding: 12px; border-radius: 4px; margin-top: 16px; }}
                .data-row {{ display: flex; justify-content: space-between; padding: 4px 0; }}
                .data-label {{ color: #666; }}
                .data-value {{ font-weight: 600; color: #333; }}
                .footer {{ padding: 16px 20px; border-top: 1px solid #eee; font-size: 12px; color: #999; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <div class="type">{notification.type.value}</div>
                    <h1>{notification.title}</h1>
                </div>
                <div class="content">
                    <p>{notification.content}</p>
                    {self._render_data(notification.data) if notification.data else ""}
                </div>
                <div class="footer">
                    ArcticQuant Notification System
                </div>
            </div>
        </body>
        </html>
        """

    def _render_data(self, data: Dict) -> str:
        rows = "".join(
            [
                f'<div class="data-row"><span class="data-label">{k}</span><span class="data-value">{v}</span></div>'
                for k, v in data.items()
            ]
        )
        return f'<div class="data">{rows}</div>'


class WeChatWorkChannel(NotificationChannel):
    def __init__(self, webhook_url: Optional[str] = None):
        settings = get_settings()
        self.webhook_url = webhook_url or getattr(settings, "WECHAT_WORK_WEBHOOK", "")

    def is_configured(self) -> bool:
        return bool(self.webhook_url)

    async def send(self, notification: Notification) -> bool:
        if not self.is_configured():
            logger.warning("WeChat Work channel not configured")
            return False

        try:
            content = f"**{notification.title}**\n\n{notification.content}"

            if notification.data:
                content += "\n\n" + "\n".join([f"> {k}: {v}" for k, v in notification.data.items()])

            payload = {"msgtype": "markdown", "markdown": {"content": content}}

            async with httpx.AsyncClient() as client:
                response = await client.post(self.webhook_url, json=payload)
                response.raise_for_status()

            logger.info(f"WeChat Work message sent: {notification.title}")
            return True

        except Exception as e:
            logger.error(f"WeChat Work send failed: {e}")
            return False


class DingTalkChannel(NotificationChannel):
    def __init__(self, webhook_url: Optional[str] = None, secret: Optional[str] = None):
        settings = get_settings()
        self.webhook_url = webhook_url or getattr(settings, "DINGTALK_WEBHOOK", "")
        self.secret = secret or getattr(settings, "DINGTALK_SECRET", "")

    def is_configured(self) -> bool:
        return bool(self.webhook_url)

    async def send(self, notification: Notification) -> bool:
        if not self.is_configured():
            logger.warning("DingTalk channel not configured")
            return False

        try:
            content = f"### {notification.title}\n\n{notification.content}"

            if notification.data:
                content += "\n\n" + "\n".join(
                    [f"- **{k}**: {v}" for k, v in notification.data.items()]
                )

            payload = {
                "msgtype": "markdown",
                "markdown": {"title": notification.title, "text": content},
            }

            url = self.webhook_url
            if self.secret:
                import time
                import hmac
                import hashlib
                import base64
                import urllib.parse

                timestamp = str(round(time.time() * 1000))
                sign_str = f"{timestamp}\n{self.secret}"
                sign = urllib.parse.quote_plus(
                    base64.b64encode(
                        hmac.new(
                            self.secret.encode("utf-8"), sign_str.encode("utf-8"), hashlib.sha256
                        ).digest()
                    )
                )
                url = f"{self.webhook_url}&timestamp={timestamp}&sign={sign}"

            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()

            logger.info(f"DingTalk message sent: {notification.title}")
            return True

        except Exception as e:
            logger.error(f"DingTalk send failed: {e}")
            return False


class NotificationService:
    def __init__(self):
        self.channels: List[NotificationChannel] = []
        self._init_channels()

    def _init_channels(self):
        email = EmailChannel()
        if email.is_configured():
            self.channels.append(email)

        wechat = WeChatWorkChannel()
        if wechat.is_configured():
            self.channels.append(wechat)

        dingtalk = DingTalkChannel()
        if dingtalk.is_configured():
            self.channels.append(dingtalk)

        logger.info(f"Notification service initialized with {len(self.channels)} channel(s)")

    def add_channel(self, channel: NotificationChannel):
        if channel.is_configured():
            self.channels.append(channel)

    async def send(self, notification: Notification) -> Dict[str, bool]:
        results = {}

        for channel in self.channels:
            channel_name = channel.__class__.__name__
            try:
                results[channel_name] = await channel.send(notification)
            except Exception as e:
                logger.error(f"Channel {channel_name} failed: {e}")
                results[channel_name] = False

        return results

    async def send_signal_notification(
        self, code: str, signal_type: str, score: float, recommendation: str
    ):
        notification = Notification(
            type=NotificationType.SIGNAL,
            title=f"AI 信号: {code} - {recommendation}",
            content=f"股票 {code} 触发 {recommendation} 信号",
            data={
                "股票代码": code,
                "信号类型": signal_type,
                "综合评分": f"{score:.2f}",
                "建议操作": recommendation,
            },
            priority="high" if recommendation in ["BUY", "SELL"] else "normal",
        )
        return await self.send(notification)

    async def send_trade_notification(
        self, code: str, direction: str, price: float, volume: int, amount: float
    ):
        notification = Notification(
            type=NotificationType.TRADE,
            title=f"成交通知: {direction} {code}",
            content=f"订单已成交",
            data={
                "股票代码": code,
                "交易方向": direction,
                "成交价格": f"{price:.2f}",
                "成交数量": str(volume),
                "成交金额": f"{amount:.2f}",
            },
            priority="high",
        )
        return await self.send(notification)

    async def send_risk_alert(self, alert_type: str, message: str, details: Optional[Dict] = None):
        notification = Notification(
            type=NotificationType.RISK,
            title=f"风险提醒: {alert_type}",
            content=message,
            data=details,
            priority="urgent",
        )
        return await self.send(notification)

    async def send_daily_report(
        self, date: str, total_profit: float, profit_pct: float, trade_count: int, positions: int
    ):
        notification = Notification(
            type=NotificationType.DAILY_REPORT,
            title=f"每日报告 - {date}",
            content="今日交易总结",
            data={
                "日期": date,
                "当日盈亏": f"{total_profit:+.2f}",
                "收益率": f"{profit_pct:+.2%}",
                "交易次数": str(trade_count),
                "持仓数量": str(positions),
            },
            priority="normal",
        )
        return await self.send(notification)


notification_service = NotificationService()
