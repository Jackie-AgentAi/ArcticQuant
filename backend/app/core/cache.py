import redis.asyncio as redis
from typing import Optional, Any, Dict, List
import json
import logging
from functools import wraps

from backend.app.config import settings

logger = logging.getLogger(__name__)


class RedisCache:
    """Redis 缓存服务"""

    def __init__(self):
        self._client: Optional[redis.Redis] = None

    async def connect(self):
        """连接Redis，如果连接失败则记录警告但不阻止服务启动"""
        try:
            self._client = redis.from_url(
                settings.redis_url, encoding="utf-8", decode_responses=True
            )
            await self._client.ping()
            logger.info("Redis connection established")
        except Exception as e:
            logger.warning(f"Redis connection failed: {e}. Service will continue without cache.")
            logger.warning("Please ensure Redis is running and configured correctly.")
            self._client = None

    async def disconnect(self):
        if self._client:
            await self._client.close()
            logger.info("Redis connection closed")

    def is_connected(self) -> bool:
        return self._client is not None

    # ========== 基础操作 ==========

    async def get(self, key: str) -> Optional[str]:
        if not self._client:
            return None
        return await self._client.get(key)

    async def set(self, key: str, value: str, expire: Optional[int] = None) -> bool:
        if not self._client:
            return False
        await self._client.set(key, value, ex=expire)
        return True

    async def delete(self, key: str) -> bool:
        if not self._client:
            return False
        await self._client.delete(key)
        return True

    async def exists(self, key: str) -> bool:
        if not self._client:
            return False
        return await self._client.exists(key) > 0

    async def incr(self, key: str) -> int:
        if not self._client:
            return 0
        return await self._client.incr(key)

    async def expire(self, key: str, seconds: int) -> bool:
        if not self._client:
            return False
        return await self._client.expire(key, seconds)

    # ========== Hash 操作 ==========

    async def hget(self, name: str, key: str) -> Optional[str]:
        if not self._client:
            return None
        return await self._client.hget(name, key)

    async def hset(self, name: str, key: str, value: str) -> bool:
        if not self._client:
            return False
        await self._client.hset(name, key, value)
        return True

    async def hgetall(self, name: str) -> dict:
        if not self._client:
            return {}
        return await self._client.hgetall(name)

    async def hdel(self, name: str, key: str) -> bool:
        if not self._client:
            return False
        await self._client.hdel(name, key)
        return True

    # ========== JSON 操作 ==========

    async def get_json(self, key: str) -> Optional[Any]:
        value = await self.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                logger.error(f"JSON decode error for key: {key}")
        return None

    async def set_json(self, key: str, value: Any, expire: Optional[int] = None) -> bool:
        try:
            json_str = json.dumps(value, ensure_ascii=False)
            return await self.set(key, json_str, expire)
        except Exception as e:
            logger.error(f"JSON encode error: {e}")
            return False

    # ========== 股票数据缓存 ==========

    async def get_stock_quote(self, code: str) -> Optional[Dict]:
        """获取股票行情缓存"""
        return await self.get_json(f"stock:quote:{code}")

    async def set_stock_quote(self, code: str, data: Dict, expire: int = 60) -> bool:
        """设置股票行情缓存 (60秒过期)"""
        return await self.set_json(f"stock:quote:{code}", data, expire)

    async def get_stock_kline(self, code: str, freq: str = "daily") -> Optional[Dict]:
        """获取股票K线缓存"""
        return await self.get_json(f"stock:kline:{code}:{freq}")

    async def set_stock_kline(
        self, code: str, data: Dict, freq: str = "daily", expire: int = 300
    ) -> bool:
        """设置股票K线缓存 (5分钟过期)"""
        return await self.set_json(f"stock:kline:{code}:{freq}", data, expire)

    async def get_stock_factors(self, code: str) -> Optional[Dict]:
        """获取股票因子缓存"""
        return await self.get_json(f"stock:factors:{code}")

    async def set_stock_factors(self, code: str, data: Dict, expire: int = 600) -> bool:
        """设置股票因子缓存 (10分钟过期)"""
        return await self.set_json(f"stock:factors:{code}", data, expire)

    async def get_market_summary(self) -> Optional[Dict]:
        """获取市场概览缓存"""
        return await self.get_json("market:summary")

    async def set_market_summary(self, data: Dict, expire: int = 30) -> bool:
        """设置市场概览缓存 (30秒过期)"""
        return await self.set_json("market:summary", data, expire)

    # ========== AI 信号缓存 ==========

    async def get_ai_signal(self, code: str) -> Optional[Dict]:
        """获取 AI 信号缓存"""
        return await self.get_json(f"ai:signal:{code}")

    async def set_ai_signal(self, code: str, data: Dict, expire: int = 300) -> bool:
        """设置 AI 信号缓存 (5分钟过期)"""
        return await self.set_json(f"ai:signal:{code}", data, expire)

    # ========== 缓存清理 ==========

    async def invalidate_stock_cache(self, code: str) -> None:
        """清除股票相关缓存"""
        if not self._client:
            return
        patterns = [
            f"stock:quote:{code}",
            f"stock:kline:{code}:*",
            f"stock:factors:{code}",
            f"ai:signal:{code}",
        ]
        for pattern in patterns:
            keys = await self._client.keys(pattern)
            if keys:
                await self._client.delete(*keys)

    async def invalidate_all_caches(self) -> None:
        """清除所有缓存 (谨慎使用)"""
        if self._client:
            keys = await self._client.keys("arcticquant:*")
            if keys:
                await self._client.delete(*keys)
            logger.info("All caches invalidated")


cache = RedisCache()


async def get_cache() -> RedisCache:
    return cache


# ========== 缓存装饰器 ==========


def cached(expire_seconds: int = 300, key_prefix: str = ""):
    """
    缓存装饰器

    Args:
        expire_seconds: 缓存过期时间
        key_prefix: 缓存 key 前缀
    """

    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # 构建缓存 key
            key_parts = [key_prefix, func.__module__, func.__name__]
            key_parts.extend(str(arg) for arg in args)
            key_parts.extend(f"{k}={v}" for k, v in sorted(kwargs.items()))
            cache_key = ":".join(key_parts)

            # 获取缓存
            cache_instance = await get_cache()
            cached_result = await cache_instance.get_json(cache_key)
            if cached_result is not None:
                logger.debug(f"Cache hit: {cache_key}")
                return cached_result

            # 执行函数
            result = await func(*args, **kwargs)

            # 缓存结果
            if result is not None:
                await cache_instance.set_json(cache_key, result, expire_seconds)
                logger.debug(f"Cache set: {cache_key}")

            return result

        return wrapper

    return decorator
