"""
InfluxDB 服务
用于存储分钟K线、Tick数据等时序数据
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS, ASYNCHRONOUS

from backend.app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class InfluxDBService:
    """InfluxDB 时序数据库服务"""

    def __init__(self):
        self._client: Optional[InfluxDBClient] = None
        self._write_api = None
        self._query_api = None
        self._initialized = False

    async def initialize(self) -> bool:
        """初始化 InfluxDB 连接"""
        try:
            if not settings.INFLUXDB_TOKEN:
                logger.warning("InfluxDB token not configured")
                return False

            self._client = InfluxDBClient(
                url=settings.INFLUXDB_URL,
                token=settings.INFLUXDB_TOKEN,
                org=settings.INFLUXDB_ORG,
                timeout=30000,
            )

            # 测试连接
            health = self._client.health()
            if health.status == "pass":
                self._write_api = self._client.write_api(write_options=SYNCHRONOUS)
                self._query_api = self._client.query_api()
                self._initialized = True
                logger.info("InfluxDB connection established")
                return True
            else:
                logger.error(f"InfluxDB health check failed: {health.message}")
                return False

        except Exception as e:
            logger.warning(f"InfluxDB connection failed: {e}. Service will continue without InfluxDB.")
            self._client = None
            return False

    def is_connected(self) -> bool:
        """检查是否已连接"""
        return self._initialized and self._client is not None

    def write_minute_kline(
        self, code: str, timestamp: datetime, data: Dict[str, Any]
    ) -> bool:
        """
        写入分钟K线数据

        Args:
            code: 股票代码
            timestamp: 时间戳
            data: K线数据字典，包含 open, high, low, close, volume, amount 等
        """
        if not self.is_connected():
            return False

        try:
            point = (
                Point("minute_kline")
                .tag("code", code)
                .tag("market", code.split(".")[1] if "." in code else "UNKNOWN")
                .field("open", float(data.get("open", 0)))
                .field("high", float(data.get("high", 0)))
                .field("low", float(data.get("low", 0)))
                .field("close", float(data.get("close", 0)))
                .field("volume", int(data.get("volume", 0)))
                .field("amount", float(data.get("amount", 0)))
                .time(timestamp)
            )

            self._write_api.write(
                bucket=settings.INFLUXDB_BUCKET,
                org=settings.INFLUXDB_ORG,
                record=point,
            )

            return True

        except Exception as e:
            logger.error(f"写入分钟K线数据失败 {code}: {e}")
            return False

    def write_batch_minute_kline(
        self, code: str, kline_data: List[Dict[str, Any]]
    ) -> int:
        """
        批量写入分钟K线数据

        Args:
            code: 股票代码
            kline_data: K线数据列表，每个元素包含 timestamp 和 K线数据

        Returns:
            成功写入的数量
        """
        if not self.is_connected():
            return 0

        try:
            points = []
            for item in kline_data:
                timestamp = item.get("timestamp")
                if isinstance(timestamp, str):
                    timestamp = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
                elif not isinstance(timestamp, datetime):
                    continue

                point = (
                    Point("minute_kline")
                    .tag("code", code)
                    .tag("market", code.split(".")[1] if "." in code else "UNKNOWN")
                    .field("open", float(item.get("open", 0)))
                    .field("high", float(item.get("high", 0)))
                    .field("low", float(item.get("low", 0)))
                    .field("close", float(item.get("close", 0)))
                    .field("volume", int(item.get("volume", 0)))
                    .field("amount", float(item.get("amount", 0)))
                    .time(timestamp)
                )
                points.append(point)

            if points:
                self._write_api.write(
                    bucket=settings.INFLUXDB_BUCKET,
                    org=settings.INFLUXDB_ORG,
                    record=points,
                )

            return len(points)

        except Exception as e:
            logger.error(f"批量写入分钟K线数据失败 {code}: {e}")
            return 0

    def query_minute_kline(
        self,
        code: str,
        start_time: datetime,
        end_time: datetime,
        limit: int = 1000,
    ) -> List[Dict[str, Any]]:
        """
        查询分钟K线数据

        Args:
            code: 股票代码
            start_time: 开始时间
            end_time: 结束时间
            limit: 最大返回数量

        Returns:
            K线数据列表
        """
        if not self.is_connected():
            return []

        try:
            query = f'''
            from(bucket: "{settings.INFLUXDB_BUCKET}")
              |> range(start: {start_time.isoformat()}, stop: {end_time.isoformat()})
              |> filter(fn: (r) => r["_measurement"] == "minute_kline")
              |> filter(fn: (r) => r["code"] == "{code}")
              |> limit(n: {limit})
            '''

            result = self._query_api.query(org=settings.INFLUXDB_ORG, query=query)

            kline_data = []
            for table in result:
                for record in table.records:
                    kline_data.append(
                        {
                            "timestamp": record.get_time().isoformat(),
                            "field": record.get_field(),
                            "value": record.get_value(),
                        }
                    )

            # 将数据转换为标准格式
            return self._format_kline_data(kline_data)

        except Exception as e:
            logger.error(f"查询分钟K线数据失败 {code}: {e}")
            return []

    def _format_kline_data(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """格式化K线数据"""
        # 按时间戳分组
        grouped = {}
        for item in raw_data:
            timestamp = item["timestamp"]
            if timestamp not in grouped:
                grouped[timestamp] = {}
            grouped[timestamp][item["field"]] = item["value"]

        # 转换为列表格式
        result = []
        for timestamp, fields in sorted(grouped.items()):
            result.append(
                {
                    "timestamp": timestamp,
                    "open": fields.get("open", 0),
                    "high": fields.get("high", 0),
                    "low": fields.get("low", 0),
                    "close": fields.get("close", 0),
                    "volume": fields.get("volume", 0),
                    "amount": fields.get("amount", 0),
                }
            )

        return result

    def write_tick_data(
        self, code: str, timestamp: datetime, data: Dict[str, Any]
    ) -> bool:
        """
        写入Tick数据（逐笔成交）

        Args:
            code: 股票代码
            timestamp: 时间戳
            data: Tick数据，包含 price, volume, direction 等
        """
        if not self.is_connected():
            return False

        try:
            point = (
                Point("tick_data")
                .tag("code", code)
                .tag("market", code.split(".")[1] if "." in code else "UNKNOWN")
                .field("price", float(data.get("price", 0)))
                .field("volume", int(data.get("volume", 0)))
                .field("amount", float(data.get("amount", 0)))
                .field("direction", str(data.get("direction", "UNKNOWN")))  # BUY/SELL
                .time(timestamp)
            )

            self._write_api.write(
                bucket=settings.INFLUXDB_BUCKET,
                org=settings.INFLUXDB_ORG,
                record=point,
            )

            return True

        except Exception as e:
            logger.error(f"写入Tick数据失败 {code}: {e}")
            return False

    def close(self):
        """关闭连接"""
        if self._client:
            self._client.close()
            logger.info("InfluxDB connection closed")


# 全局实例
influxdb_service = InfluxDBService()
