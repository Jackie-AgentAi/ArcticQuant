"""
应用配置管理模块
使用Pydantic Settings进行配置验证和环境变量加载
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache
from typing import Optional
import os


class Settings(BaseSettings):
    """应用配置类"""

    # 应用配置
    APP_NAME: str = "ArcticQuant"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    SECRET_KEY: str = Field(default="your-secret-key-change-in-production")

    # 数据库配置
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "arctic"
    POSTGRES_PASSWORD: str = Field(default="arctic123")
    POSTGRES_DB: str = "arcticquant"

    # Redis配置
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: Optional[str] = None
    REDIS_DB: int = 0

    # InfluxDB配置
    INFLUXDB_URL: str = "http://localhost:8086"
    INFLUXDB_TOKEN: str = Field(default="")
    INFLUXDB_ORG: str = "arcticquant"
    INFLUXDB_BUCKET: str = "market_data"
    INFLUXDB_PASSWORD: Optional[str] = None

    # MongoDB配置
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DB: str = "arcticquant_news"
    MONGODB_PASSWORD: Optional[str] = None

    # 数据源配置
    TUSHARE_TOKEN: Optional[str] = None

    # JWT配置
    JWT_SECRET_KEY: str = Field(default="jwt-secret-key-change-in-production")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440  # 24小时

    # 交易配置
    TRADING_MODE: str = "paper"  # paper | live
    INITIAL_CAPITAL: float = 1000000.0

    # 风控配置
    MAX_POSITION_RATIO: float = 0.8
    SINGLE_STOCK_MAX: float = 0.1
    SECTOR_MAX: float = 0.3
    TAKE_PROFIT: float = 0.15
    STOP_LOSS: float = 0.08
    DAILY_LOSS_LIMIT: float = 0.03

    @property
    def postgres_url(self) -> str:
        """PostgreSQL连接URL"""
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def postgres_sync_url(self) -> str:
        """PostgreSQL同步连接URL"""
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def redis_url(self) -> str:
        """Redis连接URL"""
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()


# 导出配置实例
settings = get_settings()
