# ArcticQuant 实现计划

> **项目名称**: ArcticQuant (北极量化)
> **版本**: v1.0
> **创建日期**: 2026-01-15
> **更新日期**: 2026-01-22
> **文档状态**: 实现计划 (修订版)

---

## 目录

1. [实现概述](#1-实现概述)
2. [Phase 1: 基础设施搭建](#2-phase-1-基础设施搭建) ✅ 已完成
3. [Phase 2: AI模型开发](#3-phase-2-ai模型开发)
4. [Phase 3: 交易系统开发](#4-phase-3-交易系统开发)
5. [Phase 4: API完善与测试](#5-phase-4-api完善与测试)
6. [Phase 5: 数据初始化](#6-phase-5-数据初始化)
7. [Phase 6: 前端核心功能](#7-phase-6-前端核心功能)
8. [Phase 7: 扩展功能实现](#8-phase-7-扩展功能实现)
9. [Phase 8: 测试与优化](#9-phase-8-测试与优化)
10. [Phase 9: 部署与交付](#10-phase-9-部署与交付)
11. [开发工具配置](#11-开发工具配置)
12. [依赖关系图](#12-依赖关系图)
13. [测试策略](#13-测试策略)
14. [风险缓解措施](#14-风险缓解措施)

---

## 阶段进度总览

| 阶段 | 名称 | 状态 | 预计工期 |
|------|------|------|---------|
| Phase 1 | 基础设施搭建 | ✅ 已完成 | 1周 |
| Phase 2 | AI模型开发 | ✅ 已完成 | 2周 |
| Phase 3 | 交易系统开发 | ✅ 已完成 | 2周 |
| Phase 4 | API完善与测试 | ✅ 已完成 | 1周 |
| Phase 5 | 数据初始化 | ✅ 已完成 | 0.5周 |
| Phase 6 | 前端核心功能 | ✅ 已完成 | 2周 |
| Phase 7 | 扩展功能实现 | 🔲 待开始 | 1周 |
| Phase 8 | 测试与优化 | 🔲 待开始 | 1周 |
| Phase 9 | 部署与交付 | 🔲 待开始 | 1周 |

---

## 1. 实现概述

### 1.1 技术栈确认

| 层级 | 技术选型 | 版本要求 |
|------|---------|---------|
| **Python后端** | Python + FastAPI | Python 3.10+, FastAPI 0.100+ |
| **前端框架** | React + TypeScript + Vite | React 18+, TypeScript 5+ |
| **K线图表** | Lightweight Charts / ECharts | 最新稳定版 |
| **AI框架** | PyTorch + XGBoost + Transformers | PyTorch 2.0+, XGBoost 2.0+ |
| **关系数据库** | PostgreSQL | 15+ |
| **时序数据库** | InfluxDB | 2.7+ |
| **文档数据库** | MongoDB | 7.0+ |
| **缓存** | Redis | 7.0+ |
| **消息队列** | Celery + Redis | Celery 5.3+ |
| **容器化** | Docker + Docker Compose | Docker 24+ |

### 1.2 项目目录结构

```
ArcticQuant/
├── backend/                      # Python后端
│   ├── app/                      # FastAPI应用主目录
│   │   ├── __init__.py
│   │   ├── main.py               # 应用入口
│   │   ├── config.py             # 配置管理
│   │   ├── api/                  # API路由
│   │   │   ├── __init__.py
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── stocks.py     # 股票数据API
│   │   │   │   ├── ai.py         # AI服务API
│   │   │   │   ├── trading.py    # 交易API
│   │   │   │   ├── backtest.py   # 回测API
│   │   │   │   └── websocket.py  # WebSocket处理
│   │   │   └── deps.py           # 依赖注入
│   │   ├── core/                 # 核心模块
│   │   │   ├── __init__.py
│   │   │   ├── security.py       # 认证授权
│   │   │   ├── database.py       # 数据库连接
│   │   │   └── cache.py          # 缓存管理
│   │   ├── models/               # 数据模型
│   │   │   ├── __init__.py
│   │   │   ├── stock.py          # 股票模型
│   │   │   ├── signal.py         # 信号模型
│   │   │   ├── trade.py          # 交易模型
│   │   │   └── user.py           # 用户模型
│   │   ├── schemas/              # Pydantic模式
│   │   │   ├── __init__.py
│   │   │   ├── stock.py
│   │   │   ├── signal.py
│   │   │   └── trade.py
│   │   └── services/             # 业务服务
│   │       ├── __init__.py
│   │       ├── data_service.py   # 数据服务
│   │       ├── factor_service.py # 因子服务
│   │       └── notification.py   # 通知服务
│   ├── ai/                       # AI模型模块
│   │   ├── __init__.py
│   │   ├── agents/               # AI Agent
│   │   │   ├── __init__.py
│   │   │   ├── base.py           # Agent基类
│   │   │   ├── factor_agent.py   # 多因子Agent
│   │   │   ├── lstm_agent.py     # LSTM Agent
│   │   │   ├── sentiment_agent.py# 情绪Agent
│   │   │   ├── risk_agent.py     # 风险Agent
│   │   │   ├── consensus.py      # 共识引擎
│   │   │   └── execution_agent.py# 执行Agent
│   │   ├── xgboost/              # XGBoost模型
│   │   │   ├── __init__.py
│   │   │   ├── model.py          # 模型定义
│   │   │   ├── trainer.py        # 训练器
│   │   │   ├── predictor.py      # 预测器
│   │   │   └── evaluator.py      # 评估器
│   │   ├── lstm/                 # LSTM模型
│   │   │   ├── __init__.py
│   │   │   ├── model.py          # 模型定义
│   │   │   ├── dataset.py        # 数据集
│   │   │   ├── trainer.py        # 训练器
│   │   │   └── predictor.py      # 预测器
│   │   └── sentiment/            # 情绪分析
│   │       ├── __init__.py
│   │       ├── analyzer.py       # 分析器
│   │       ├── preprocessor.py   # 预处理
│   │       └── model.py          # FinBERT模型
│   ├── data/                     # 数据处理模块
│   │   ├── __init__.py
│   │   ├── fetchers/             # 数据获取
│   │   │   ├── __init__.py
│   │   │   ├── base.py           # 基类
│   │   │   ├── tushare.py        # Tushare接口
│   │   │   ├── akshare.py        # AKShare接口
│   │   │   └── news.py           # 新闻爬虫
│   │   ├── processors/           # 数据处理
│   │   │   ├── __init__.py
│   │   │   ├── cleaner.py        # 数据清洗
│   │   │   ├── normalizer.py     # 标准化
│   │   │   └── adjuster.py       # 复权处理
│   │   └── factors/              # 因子计算
│   │       ├── __init__.py
│   │       ├── base.py           # 因子基类
│   │       ├── value.py          # 价值因子
│   │       ├── growth.py         # 成长因子
│   │       ├── quality.py        # 质量因子
│   │       ├── momentum.py       # 动量因子
│   │       ├── volatility.py     # 波动因子
│   │       ├── liquidity.py      # 流动性因子
│   │       └── technical.py      # 技术因子
│   ├── trading/                  # 交易系统
│   │   ├── __init__.py
│   │   ├── engine/               # 交易引擎
│   │   │   ├── __init__.py
│   │   │   ├── base.py           # 引擎基类
│   │   │   ├── paper.py          # 模拟交易
│   │   │   └── live.py           # 实盘交易
│   │   ├── risk/                 # 风险控制
│   │   │   ├── __init__.py
│   │   │   ├── manager.py        # 风险管理器
│   │   │   ├── position.py       # 仓位控制
│   │   │   └── stop_loss.py      # 止损止盈
│   │   ├── adapters/             # 券商适配器
│   │   │   ├── __init__.py
│   │   │   ├── base.py           # 适配器基类
│   │   │   ├── qmt.py            # 同花顺QMT
│   │   │   └── xtp.py            # 中泰XTP
│   │   └── order/                # 订单管理
│   │       ├── __init__.py
│   │       ├── manager.py        # 订单管理器
│   │       └── types.py          # 订单类型
│   ├── backtest/                 # 回测系统
│   │   ├── __init__.py
│   │   ├── engine.py             # 回测引擎
│   │   ├── data_handler.py       # 数据处理
│   │   ├── executor.py           # 执行模拟
│   │   ├── analyzer.py           # 结果分析
│   │   └── optimizer.py          # 参数优化
│   └── tasks/                    # Celery任务
│       ├── __init__.py
│       ├── data_tasks.py         # 数据任务
│       ├── model_tasks.py        # 模型任务
│       └── trading_tasks.py      # 交易任务
├── frontend/                     # React前端
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── index.html
│   ├── public/
│   └── src/
│       ├── main.tsx              # 入口文件
│       ├── App.tsx               # 根组件
│       ├── vite-env.d.ts
│       ├── components/           # 通用组件
│       │   ├── common/           # 基础组件
│       │   │   ├── Button.tsx
│       │   │   ├── Card.tsx
│       │   │   ├── Table.tsx
│       │   │   └── Modal.tsx
│       │   ├── charts/           # 图表组件
│       │   │   ├── KLineChart.tsx
│       │   │   ├── LineChart.tsx
│       │   │   └── PieChart.tsx
│       │   └── trading/          # 交易组件
│       │       ├── OrderPanel.tsx
│       │       ├── PositionList.tsx
│       │       └── SignalCard.tsx
│       ├── pages/                # 页面组件
│       │   ├── Dashboard.tsx     # 仪表盘
│       │   ├── Trading.tsx       # 看盘交易
│       │   ├── Backtest.tsx      # 回测页面
│       │   ├── AISignals.tsx     # AI信号
│       │   └── Settings.tsx      # 设置
│       ├── hooks/                # 自定义Hooks
│       │   ├── useWebSocket.ts
│       │   ├── useStockData.ts
│       │   └── useAuth.ts
│       ├── services/             # API服务
│       │   ├── api.ts            # API客户端
│       │   ├── stockService.ts
│       │   ├── tradingService.ts
│       │   └── aiService.ts
│       ├── stores/               # 状态管理
│       │   ├── index.ts
│       │   ├── stockStore.ts
│       │   ├── tradingStore.ts
│       │   └── userStore.ts
│       ├── types/                # TypeScript类型
│       │   ├── stock.ts
│       │   ├── trading.ts
│       │   └── ai.ts
│       └── utils/                # 工具函数
│           ├── format.ts
│           ├── calculate.ts
│           └── constants.ts
├── configs/                      # 配置文件
│   ├── settings.yaml             # 主配置
│   ├── logging.yaml              # 日志配置
│   └── factors.yaml              # 因子配置
├── scripts/                      # 脚本
│   ├── init_db.py                # 初始化数据库
│   ├── fetch_data.py             # 数据获取脚本
│   └── train_models.py           # 模型训练脚本
├── tests/                        # 测试
│   ├── backend/
│   │   ├── test_api/
│   │   ├── test_ai/
│   │   ├── test_data/
│   │   └── test_trading/
│   └── frontend/
├── docker/                       # Docker配置
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   └── nginx.conf
├── docs/                         # 文档
│   ├── 0001-spec.md
│   └── 0002-implementation-plan.md
├── data/                         # 数据目录
│   ├── models/                   # 模型文件
│   └── cache/                    # 缓存文件
├── docker-compose.yml
├── requirements.txt
├── pyproject.toml
└── README.md
```

---

## 2. Phase 1: 基础设施搭建

### 2.1 环境与配置 (Step 1)

#### 2.1.1 创建项目配置文件

**文件: `backend/app/config.py`**

```python
"""
应用配置管理模块
使用Pydantic Settings进行配置验证和环境变量加载
"""
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional

class Settings(BaseSettings):
    """应用配置类"""

    # 应用配置
    APP_NAME: str = "ArcticQuant"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    SECRET_KEY: str

    # 数据库配置
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "arctic"
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str = "arcticquant"

    # Redis配置
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: Optional[str] = None

    # InfluxDB配置
    INFLUXDB_URL: str = "http://localhost:8086"
    INFLUXDB_TOKEN: str
    INFLUXDB_ORG: str = "arcticquant"
    INFLUXDB_BUCKET: str = "market_data"

    # MongoDB配置
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DB: str = "arcticquant_news"

    # 数据源配置
    TUSHARE_TOKEN: Optional[str] = None

    # JWT配置
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440  # 24小时

    @property
    def postgres_url(self) -> str:
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def redis_url(self) -> str:
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/0"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()
```

**文件: `configs/settings.yaml`**

```yaml
# ArcticQuant 主配置文件

app:
  name: ArcticQuant
  version: 1.0.0
  debug: false

# 交易配置
trading:
  mode: paper  # paper | live
  initial_capital: 1000000  # 初始资金100万

  # 风控参数
  risk:
    max_position_ratio: 0.8      # 最大总仓位
    single_stock_max: 0.1        # 单票最大仓位
    sector_max: 0.3              # 单行业最大仓位
    take_profit: 0.15            # 止盈
    stop_loss: 0.08              # 止损
    trailing_stop: 0.05          # 移动止损
    daily_loss_limit: 0.03       # 日亏损限制
    weekly_loss_limit: 0.08      # 周亏损限制
    max_trades_per_day: 20       # 每日最大交易次数

# 数据配置
data:
  # 数据源优先级
  sources:
    - tushare
    - akshare

  # 数据更新时间
  schedule:
    daily_kline: "18:00"         # 日K更新时间
    factor_update: "19:00"       # 因子更新时间
    news_fetch: "*/5 * * * *"   # 新闻5分钟抓取

# AI模型配置
ai:
  xgboost:
    n_estimators: 500
    max_depth: 6
    learning_rate: 0.05
    subsample: 0.8
    colsample_bytree: 0.8
    early_stopping_rounds: 50

  lstm:
    sequence_length: 60
    lstm_units: [128, 64]
    dropout_rate: 0.3
    attention_heads: 4
    batch_size: 64
    epochs: 100
    learning_rate: 0.001
    patience: 10

# Agent配置
agents:
  consensus:
    voting_method: weighted      # weighted | majority | unanimous
    weights:
      factor_agent: 0.35
      lstm_agent: 0.35
      sentiment_agent: 0.30
    threshold: 0.6               # 信号触发阈值

# 回测配置
backtest:
  default_commission: 0.0003     # 佣金万三
  stamp_duty: 0.001              # 印花税千一
  slippage: 0.001                # 滑点
```

#### 2.1.2 Docker环境配置

**文件: `docker-compose.yml`**

```yaml
version: '3.8'

services:
  # PostgreSQL - 关系数据库
  postgres:
    image: postgres:15-alpine
    container_name: arctic_postgres
    environment:
      POSTGRES_USER: arctic
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: arcticquant
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./scripts/init_db.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U arctic -d arcticquant"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Redis - 缓存和消息队列
  redis:
    image: redis:7-alpine
    container_name: arctic_redis
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  # InfluxDB - 时序数据库
  influxdb:
    image: influxdb:2.7-alpine
    container_name: arctic_influxdb
    environment:
      DOCKER_INFLUXDB_INIT_MODE: setup
      DOCKER_INFLUXDB_INIT_USERNAME: admin
      DOCKER_INFLUXDB_INIT_PASSWORD: ${INFLUXDB_PASSWORD}
      DOCKER_INFLUXDB_INIT_ORG: arcticquant
      DOCKER_INFLUXDB_INIT_BUCKET: market_data
      DOCKER_INFLUXDB_INIT_ADMIN_TOKEN: ${INFLUXDB_TOKEN}
    volumes:
      - influxdb_data:/var/lib/influxdb2
    ports:
      - "8086:8086"

  # MongoDB - 文档数据库
  mongodb:
    image: mongo:7.0
    container_name: arctic_mongodb
    environment:
      MONGO_INITDB_ROOT_USERNAME: admin
      MONGO_INITDB_ROOT_PASSWORD: ${MONGODB_PASSWORD}
    volumes:
      - mongodb_data:/data/db
    ports:
      - "27017:27017"

  # 后端服务
  backend:
    build:
      context: .
      dockerfile: docker/Dockerfile.backend
    container_name: arctic_backend
    environment:
      - POSTGRES_HOST=postgres
      - REDIS_HOST=redis
      - INFLUXDB_URL=http://influxdb:8086
      - MONGODB_URL=mongodb://admin:${MONGODB_PASSWORD}@mongodb:27017
    volumes:
      - ./backend:/app/backend
      - ./configs:/app/configs
      - ./data:/app/data
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
      influxdb:
        condition: service_started
      mongodb:
        condition: service_started

  # Celery Worker
  celery_worker:
    build:
      context: .
      dockerfile: docker/Dockerfile.backend
    container_name: arctic_celery_worker
    command: celery -A backend.tasks worker -l INFO
    environment:
      - POSTGRES_HOST=postgres
      - REDIS_HOST=redis
    volumes:
      - ./backend:/app/backend
      - ./configs:/app/configs
      - ./data:/app/data
    depends_on:
      - backend
      - redis

  # Celery Beat (定时任务)
  celery_beat:
    build:
      context: .
      dockerfile: docker/Dockerfile.backend
    container_name: arctic_celery_beat
    command: celery -A backend.tasks beat -l INFO
    environment:
      - POSTGRES_HOST=postgres
      - REDIS_HOST=redis
    volumes:
      - ./backend:/app/backend
      - ./configs:/app/configs
    depends_on:
      - celery_worker

  # 前端服务
  frontend:
    build:
      context: .
      dockerfile: docker/Dockerfile.frontend
    container_name: arctic_frontend
    ports:
      - "3000:80"
    depends_on:
      - backend

volumes:
  postgres_data:
  redis_data:
  influxdb_data:
  mongodb_data:
```

**文件: `docker/Dockerfile.backend`**

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 安装Python依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制代码
COPY backend/ ./backend/
COPY configs/ ./configs/

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

**文件: `requirements.txt`**

```
# Web框架
fastapi>=0.100.0
uvicorn[standard]>=0.23.0
websockets>=11.0
python-multipart>=0.0.6

# 数据库
sqlalchemy>=2.0.0
asyncpg>=0.28.0
alembic>=1.12.0
redis>=5.0.0
influxdb-client>=1.36.0
pymongo>=4.5.0

# 数据处理
pandas>=2.0.0
numpy>=1.24.0
scipy>=1.11.0

# AI/ML
torch>=2.0.0
xgboost>=2.0.0
scikit-learn>=1.3.0
transformers>=4.30.0

# 数据源
tushare>=1.2.0
akshare>=1.10.0

# 任务队列
celery>=5.3.0

# 工具
pydantic>=2.0.0
pydantic-settings>=2.0.0
pyyaml>=6.0
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.0
httpx>=0.24.0

# 技术指标
ta-lib>=0.4.0
talib-binary>=0.4.0

# 测试
pytest>=7.4.0
pytest-asyncio>=0.21.0
pytest-cov>=4.1.0
```

---

### 2.2 数据库设计与初始化 (Step 2)

#### 2.2.1 数据库模型定义

**文件: `backend/app/models/stock.py`**

```python
"""
股票相关数据模型
"""
from sqlalchemy import Column, String, Date, Integer, Numeric, DateTime, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base

class StockInfo(Base):
    """股票基本信息表"""
    __tablename__ = "stock_info"

    code = Column(String(10), primary_key=True, comment="股票代码")
    name = Column(String(50), nullable=False, comment="股票名称")
    market = Column(String(10), nullable=False, comment="市场(SH/SZ/BJ)")
    industry = Column(String(50), comment="所属行业")
    sector = Column(String(50), comment="所属板块")
    list_date = Column(Date, comment="上市日期")
    delist_date = Column(Date, comment="退市日期")
    status = Column(String(10), default="ACTIVE", comment="状态(ACTIVE/SUSPENDED/DELISTED)")
    is_st = Column(Boolean, default=False, comment="是否ST")
    is_hs300 = Column(Boolean, default=False, comment="是否沪深300成分股")
    is_zz500 = Column(Boolean, default=False, comment="是否中证500成分股")
    total_share = Column(Numeric(18, 2), comment="总股本(万股)")
    float_share = Column(Numeric(18, 2), comment="流通股本(万股)")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    daily_klines = relationship("DailyKline", back_populates="stock")
    factor_data = relationship("FactorData", back_populates="stock")


class DailyKline(Base):
    """日K线数据表"""
    __tablename__ = "daily_kline"
    __table_args__ = (
        Index('idx_daily_kline_date', 'trade_date'),
        Index('idx_daily_kline_code_date', 'code', 'trade_date'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), ForeignKey("stock_info.code"), nullable=False)
    trade_date = Column(Date, nullable=False, comment="交易日期")
    open = Column(Numeric(10, 2), comment="开盘价")
    high = Column(Numeric(10, 2), comment="最高价")
    low = Column(Numeric(10, 2), comment="最低价")
    close = Column(Numeric(10, 2), comment="收盘价")
    pre_close = Column(Numeric(10, 2), comment="昨收价")
    change = Column(Numeric(10, 2), comment="涨跌额")
    pct_chg = Column(Numeric(8, 4), comment="涨跌幅(%)")
    volume = Column(Numeric(18, 0), comment="成交量(手)")
    amount = Column(Numeric(18, 2), comment="成交额(千元)")
    turnover_rate = Column(Numeric(8, 4), comment="换手率(%)")

    # 复权价格
    adj_factor = Column(Numeric(10, 6), default=1.0, comment="复权因子")

    stock = relationship("StockInfo", back_populates="daily_klines")


class FactorData(Base):
    """因子数据表"""
    __tablename__ = "factor_data"
    __table_args__ = (
        Index('idx_factor_date', 'trade_date'),
        Index('idx_factor_code_date', 'code', 'trade_date'),
        Index('idx_factor_name', 'factor_name'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), ForeignKey("stock_info.code"), nullable=False)
    trade_date = Column(Date, nullable=False, comment="交易日期")
    factor_name = Column(String(50), nullable=False, comment="因子名称")
    factor_value = Column(Numeric(18, 8), comment="因子值")
    factor_rank = Column(Numeric(8, 4), comment="因子排名(百分位)")

    stock = relationship("StockInfo", back_populates="factor_data")


class FinancialData(Base):
    """财务数据表"""
    __tablename__ = "financial_data"
    __table_args__ = (
        Index('idx_financial_code_period', 'code', 'report_period'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), ForeignKey("stock_info.code"), nullable=False)
    report_period = Column(Date, nullable=False, comment="报告期")
    announce_date = Column(Date, comment="公告日期")

    # 利润表指标
    revenue = Column(Numeric(18, 2), comment="营业收入")
    net_profit = Column(Numeric(18, 2), comment="净利润")
    gross_profit = Column(Numeric(18, 2), comment="毛利润")
    operating_profit = Column(Numeric(18, 2), comment="营业利润")

    # 资产负债表指标
    total_assets = Column(Numeric(18, 2), comment="总资产")
    total_liab = Column(Numeric(18, 2), comment="总负债")
    total_equity = Column(Numeric(18, 2), comment="股东权益")

    # 比率指标
    roe = Column(Numeric(8, 4), comment="净资产收益率(%)")
    roa = Column(Numeric(8, 4), comment="总资产收益率(%)")
    gross_margin = Column(Numeric(8, 4), comment="毛利率(%)")
    net_margin = Column(Numeric(8, 4), comment="净利率(%)")
    asset_turnover = Column(Numeric(8, 4), comment="资产周转率")
    debt_ratio = Column(Numeric(8, 4), comment="资产负债率(%)")

    # 估值指标
    pe_ttm = Column(Numeric(10, 2), comment="市盈率TTM")
    pb = Column(Numeric(10, 2), comment="市净率")
    ps_ttm = Column(Numeric(10, 2), comment="市销率TTM")

    # 成长指标
    revenue_yoy = Column(Numeric(8, 4), comment="营收同比增长(%)")
    net_profit_yoy = Column(Numeric(8, 4), comment="净利润同比增长(%)")
    roe_yoy = Column(Numeric(8, 4), comment="ROE同比变化")
```

**文件: `backend/app/models/signal.py`**

```python
"""
AI信号相关数据模型
"""
from sqlalchemy import Column, String, Integer, Numeric, DateTime, Boolean, Text, JSON, Index
from datetime import datetime
from .base import Base

class AISignal(Base):
    """AI交易信号表"""
    __tablename__ = "ai_signals"
    __table_args__ = (
        Index('idx_signal_code_time', 'code', 'created_at'),
        Index('idx_signal_type', 'signal_type'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    code = Column(String(10), nullable=False, comment="股票代码")

    # 信号类型
    signal_type = Column(String(20), nullable=False, comment="信号类型(BUY/SELL/HOLD)")
    signal_strength = Column(Numeric(5, 2), comment="信号强度(0-100)")

    # 各Agent评分
    factor_score = Column(Numeric(5, 4), comment="多因子评分(0-1)")
    factor_confidence = Column(Numeric(5, 4), comment="多因子置信度")
    factor_details = Column(JSON, comment="多因子详情")

    lstm_prediction = Column(Integer, comment="LSTM预测(0:跌/1:震荡/2:涨)")
    lstm_prob = Column(JSON, comment="LSTM各类别概率")
    lstm_confidence = Column(Numeric(5, 4), comment="LSTM置信度")

    sentiment_score = Column(Numeric(5, 4), comment="情绪分数(-1~1)")
    sentiment_count = Column(Integer, comment="相关新闻数量")
    sentiment_details = Column(JSON, comment="情绪分析详情")

    # 共识结果
    consensus_score = Column(Numeric(5, 4), comment="共识评分(0-1)")
    consensus_method = Column(String(20), comment="共识方法")

    # 执行状态
    is_executed = Column(Boolean, default=False, comment="是否已执行")
    executed_at = Column(DateTime, comment="执行时间")
    executed_price = Column(Numeric(10, 2), comment="执行价格")

    # 风险评估
    risk_level = Column(String(10), comment="风险等级(LOW/MEDIUM/HIGH)")
    position_suggestion = Column(Numeric(5, 4), comment="建议仓位比例")

    # 备注
    notes = Column(Text, comment="备注信息")


class AgentLog(Base):
    """Agent运行日志表"""
    __tablename__ = "agent_logs"
    __table_args__ = (
        Index('idx_agent_log_time', 'created_at'),
        Index('idx_agent_log_agent', 'agent_id'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    agent_id = Column(String(50), nullable=False, comment="Agent标识")
    agent_type = Column(String(50), nullable=False, comment="Agent类型")

    # 消息内容
    message_type = Column(String(20), comment="消息类型(signal/request/response/error)")
    payload = Column(JSON, comment="消息内容")

    # 处理信息
    processing_time_ms = Column(Integer, comment="处理耗时(毫秒)")
    status = Column(String(20), comment="状态(success/failed/timeout)")
    error_message = Column(Text, comment="错误信息")


class ModelVersion(Base):
    """模型版本管理表"""
    __tablename__ = "model_versions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    model_type = Column(String(50), nullable=False, comment="模型类型(xgboost/lstm/sentiment)")
    version = Column(String(20), nullable=False, comment="版本号")
    created_at = Column(DateTime, default=datetime.utcnow)

    # 模型信息
    model_path = Column(String(255), comment="模型文件路径")
    config = Column(JSON, comment="模型配置")

    # 训练信息
    train_start_date = Column(Date, comment="训练数据起始日期")
    train_end_date = Column(Date, comment="训练数据结束日期")
    train_samples = Column(Integer, comment="训练样本数")

    # 评估指标
    metrics = Column(JSON, comment="评估指标")

    # 状态
    is_active = Column(Boolean, default=False, comment="是否为当前激活版本")
    notes = Column(Text, comment="备注")
```

**文件: `backend/app/models/trade.py`**

```python
"""
交易相关数据模型
"""
from sqlalchemy import Column, String, Integer, Numeric, DateTime, Boolean, Text, JSON, Enum, Index
from datetime import datetime
import enum
from .base import Base

class OrderDirection(enum.Enum):
    """订单方向"""
    BUY = "BUY"
    SELL = "SELL"

class OrderStatus(enum.Enum):
    """订单状态"""
    PENDING = "PENDING"          # 待提交
    SUBMITTED = "SUBMITTED"      # 已提交
    PARTIAL_FILLED = "PARTIAL"   # 部分成交
    FILLED = "FILLED"            # 完全成交
    CANCELLED = "CANCELLED"      # 已撤销
    REJECTED = "REJECTED"        # 已拒绝
    FAILED = "FAILED"           # 失败

class Order(Base):
    """订单表"""
    __tablename__ = "orders"
    __table_args__ = (
        Index('idx_order_code', 'code'),
        Index('idx_order_status', 'status'),
        Index('idx_order_time', 'created_at'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(String(50), unique=True, nullable=False, comment="订单ID")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 订单信息
    code = Column(String(10), nullable=False, comment="股票代码")
    direction = Column(Enum(OrderDirection), nullable=False, comment="买卖方向")
    price = Column(Numeric(10, 2), nullable=False, comment="委托价格")
    volume = Column(Integer, nullable=False, comment="委托数量")
    order_type = Column(String(20), default="LIMIT", comment="订单类型(LIMIT/MARKET)")

    # 成交信息
    filled_volume = Column(Integer, default=0, comment="成交数量")
    filled_amount = Column(Numeric(18, 2), default=0, comment="成交金额")
    avg_price = Column(Numeric(10, 2), comment="成交均价")
    commission = Column(Numeric(10, 2), default=0, comment="手续费")

    # 状态
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING)

    # 来源
    strategy_name = Column(String(50), comment="策略名称")
    signal_id = Column(Integer, comment="关联信号ID")

    # 备注
    notes = Column(Text, comment="备注")


class Trade(Base):
    """成交记录表"""
    __tablename__ = "trades"
    __table_args__ = (
        Index('idx_trade_code', 'code'),
        Index('idx_trade_time', 'trade_time'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    trade_id = Column(String(50), unique=True, nullable=False, comment="成交ID")
    order_id = Column(String(50), nullable=False, comment="订单ID")
    trade_time = Column(DateTime, nullable=False, comment="成交时间")

    # 成交信息
    code = Column(String(10), nullable=False)
    direction = Column(Enum(OrderDirection), nullable=False)
    price = Column(Numeric(10, 2), nullable=False, comment="成交价格")
    volume = Column(Integer, nullable=False, comment="成交数量")
    amount = Column(Numeric(18, 2), nullable=False, comment="成交金额")
    commission = Column(Numeric(10, 2), default=0, comment="手续费")
    stamp_duty = Column(Numeric(10, 2), default=0, comment="印花税")

    # 来源
    strategy_name = Column(String(50), comment="策略名称")


class Position(Base):
    """持仓表"""
    __tablename__ = "positions"
    __table_args__ = (
        Index('idx_position_code', 'code'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), unique=True, nullable=False, comment="股票代码")

    # 持仓信息
    volume = Column(Integer, default=0, comment="持仓数量")
    available_volume = Column(Integer, default=0, comment="可用数量")
    frozen_volume = Column(Integer, default=0, comment="冻结数量")

    # 成本和盈亏
    cost_price = Column(Numeric(10, 2), comment="成本价")
    current_price = Column(Numeric(10, 2), comment="当前价")
    market_value = Column(Numeric(18, 2), comment="市值")
    profit_loss = Column(Numeric(18, 2), comment="盈亏金额")
    profit_pct = Column(Numeric(8, 4), comment="盈亏比例")

    # 日期
    open_date = Column(DateTime, comment="建仓日期")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 策略
    strategy_name = Column(String(50), comment="策略名称")


class Account(Base):
    """账户资金表"""
    __tablename__ = "account"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # 资金信息
    total_asset = Column(Numeric(18, 2), nullable=False, comment="总资产")
    market_value = Column(Numeric(18, 2), default=0, comment="持仓市值")
    available_cash = Column(Numeric(18, 2), nullable=False, comment="可用资金")
    frozen_cash = Column(Numeric(18, 2), default=0, comment="冻结资金")

    # 盈亏
    total_profit = Column(Numeric(18, 2), default=0, comment="累计盈亏")
    today_profit = Column(Numeric(18, 2), default=0, comment="今日盈亏")

    # 统计
    total_commission = Column(Numeric(18, 2), default=0, comment="累计手续费")
    trade_count = Column(Integer, default=0, comment="交易次数")
    win_count = Column(Integer, default=0, comment="盈利次数")

    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class DailyPerformance(Base):
    """每日绩效表"""
    __tablename__ = "daily_performance"
    __table_args__ = (
        Index('idx_performance_date', 'trade_date'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    trade_date = Column(DateTime, unique=True, nullable=False, comment="交易日期")

    # 净值
    nav = Column(Numeric(10, 6), nullable=False, comment="单位净值")
    total_nav = Column(Numeric(18, 2), nullable=False, comment="总净值")

    # 收益
    daily_return = Column(Numeric(8, 6), comment="日收益率")
    cumulative_return = Column(Numeric(10, 6), comment="累计收益率")

    # 基准对比
    benchmark_return = Column(Numeric(8, 6), comment="基准日收益")
    excess_return = Column(Numeric(8, 6), comment="超额收益")

    # 交易统计
    trade_count = Column(Integer, default=0, comment="当日交易次数")
    win_count = Column(Integer, default=0, comment="盈利次数")
    commission = Column(Numeric(10, 2), default=0, comment="当日手续费")

    # 持仓
    position_count = Column(Integer, comment="持仓股票数")
    position_ratio = Column(Numeric(5, 4), comment="仓位比例")
```

#### 2.2.2 数据库初始化脚本

**文件: `scripts/init_db.sql`**

```sql
-- ArcticQuant 数据库初始化脚本

-- 创建扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 创建索引函数 (用于分区表)
CREATE OR REPLACE FUNCTION create_daily_kline_partition(
    start_date DATE,
    end_date DATE
) RETURNS void AS $$
DECLARE
    partition_name TEXT;
BEGIN
    partition_name := 'daily_kline_' || to_char(start_date, 'YYYY_MM');

    EXECUTE format(
        'CREATE TABLE IF NOT EXISTS %I PARTITION OF daily_kline
         FOR VALUES FROM (%L) TO (%L)',
        partition_name,
        start_date,
        end_date
    );
END;
$$ LANGUAGE plpgsql;

-- 创建交易日历表
CREATE TABLE IF NOT EXISTS trade_calendar (
    cal_date DATE PRIMARY KEY,
    is_open BOOLEAN DEFAULT true,
    pretrade_date DATE,
    exchange VARCHAR(10) DEFAULT 'SSE'
);

-- 创建初始用户
INSERT INTO users (username, email, hashed_password, is_active, is_superuser)
VALUES ('admin', 'admin@arcticquant.com', '$2b$12$xxx...', true, true)
ON CONFLICT (username) DO NOTHING;

-- 创建初始账户
INSERT INTO account (total_asset, available_cash)
VALUES (1000000.00, 1000000.00)
ON CONFLICT DO NOTHING;

-- 添加评论说明
COMMENT ON TABLE stock_info IS '股票基本信息表';
COMMENT ON TABLE daily_kline IS '日K线数据表';
COMMENT ON TABLE factor_data IS '因子数据表';
COMMENT ON TABLE ai_signals IS 'AI交易信号表';
COMMENT ON TABLE orders IS '订单表';
COMMENT ON TABLE trades IS '成交记录表';
COMMENT ON TABLE positions IS '持仓表';
COMMENT ON TABLE account IS '账户资金表';
```

---

### 2.3 数据采集模块 (Step 3)

#### 2.3.1 数据获取基类

**文件: `backend/data/fetchers/base.py`**

```python
"""
数据获取基类
定义数据获取的标准接口
"""
from abc import ABC, abstractmethod
from typing import Optional, List
from datetime import date, datetime
import pandas as pd
import logging

logger = logging.getLogger(__name__)

class DataFetcherBase(ABC):
    """数据获取器基类"""

    def __init__(self, name: str):
        self.name = name
        self._initialized = False

    @abstractmethod
    async def initialize(self) -> bool:
        """初始化数据源连接"""
        pass

    @abstractmethod
    async def get_stock_list(self) -> pd.DataFrame:
        """
        获取股票列表
        返回字段: code, name, market, industry, list_date, status
        """
        pass

    @abstractmethod
    async def get_daily_kline(
        self,
        code: str,
        start_date: date,
        end_date: date,
        adj: str = "qfq"  # qfq: 前复权, hfq: 后复权, None: 不复权
    ) -> pd.DataFrame:
        """
        获取日K线数据
        返回字段: code, trade_date, open, high, low, close, volume, amount, ...
        """
        pass

    @abstractmethod
    async def get_financial_data(
        self,
        code: str,
        report_type: str = "annual"  # annual, quarterly
    ) -> pd.DataFrame:
        """
        获取财务数据
        返回字段: code, report_period, revenue, net_profit, roe, ...
        """
        pass

    async def get_batch_daily_kline(
        self,
        codes: List[str],
        start_date: date,
        end_date: date,
        adj: str = "qfq"
    ) -> pd.DataFrame:
        """批量获取日K线数据"""
        dfs = []
        for code in codes:
            try:
                df = await self.get_daily_kline(code, start_date, end_date, adj)
                if not df.empty:
                    dfs.append(df)
            except Exception as e:
                logger.error(f"获取 {code} K线数据失败: {e}")

        if dfs:
            return pd.concat(dfs, ignore_index=True)
        return pd.DataFrame()

    def _standardize_code(self, code: str) -> str:
        """标准化股票代码格式"""
        code = code.strip()
        if len(code) == 6:
            if code.startswith(('6', '9')):
                return f"{code}.SH"
            elif code.startswith(('0', '2', '3')):
                return f"{code}.SZ"
            elif code.startswith(('4', '8')):
                return f"{code}.BJ"
        return code
```

#### 2.3.2 Tushare数据获取器

**文件: `backend/data/fetchers/tushare.py`**

```python
"""
Tushare数据获取器
"""
import tushare as ts
import pandas as pd
from datetime import date, datetime
from typing import Optional
import asyncio
import logging

from .base import DataFetcherBase
from backend.app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

class TushareFetcher(DataFetcherBase):
    """Tushare数据获取器"""

    def __init__(self):
        super().__init__("tushare")
        self._api = None

    async def initialize(self) -> bool:
        """初始化Tushare接口"""
        try:
            token = settings.TUSHARE_TOKEN
            if not token:
                logger.warning("Tushare token未配置")
                return False

            ts.set_token(token)
            self._api = ts.pro_api()
            self._initialized = True
            logger.info("Tushare初始化成功")
            return True
        except Exception as e:
            logger.error(f"Tushare初始化失败: {e}")
            return False

    async def get_stock_list(self) -> pd.DataFrame:
        """获取A股股票列表"""
        if not self._initialized:
            await self.initialize()

        try:
            # 获取股票列表
            df = await asyncio.to_thread(
                self._api.stock_basic,
                exchange='',
                list_status='L',
                fields='ts_code,symbol,name,area,industry,market,list_date,is_hs'
            )

            # 标准化字段
            df = df.rename(columns={
                'ts_code': 'code',
                'symbol': 'symbol',
                'name': 'name',
                'industry': 'industry',
                'market': 'market',
                'list_date': 'list_date'
            })

            # 处理市场字段
            df['market'] = df['code'].apply(
                lambda x: 'SH' if x.endswith('.SH') else ('SZ' if x.endswith('.SZ') else 'BJ')
            )

            # 转换日期
            df['list_date'] = pd.to_datetime(df['list_date']).dt.date

            df['status'] = 'ACTIVE'

            return df

        except Exception as e:
            logger.error(f"获取股票列表失败: {e}")
            return pd.DataFrame()

    async def get_daily_kline(
        self,
        code: str,
        start_date: date,
        end_date: date,
        adj: str = "qfq"
    ) -> pd.DataFrame:
        """获取日K线数据"""
        if not self._initialized:
            await self.initialize()

        try:
            # Tushare日期格式
            start_str = start_date.strftime("%Y%m%d")
            end_str = end_date.strftime("%Y%m%d")

            # 根据复权类型选择接口
            if adj == "qfq":
                df = await asyncio.to_thread(
                    ts.pro_bar,
                    ts_code=code,
                    start_date=start_str,
                    end_date=end_str,
                    adj='qfq',
                    factors=['tor', 'vr']
                )
            elif adj == "hfq":
                df = await asyncio.to_thread(
                    ts.pro_bar,
                    ts_code=code,
                    start_date=start_str,
                    end_date=end_str,
                    adj='hfq'
                )
            else:
                df = await asyncio.to_thread(
                    self._api.daily,
                    ts_code=code,
                    start_date=start_str,
                    end_date=end_str
                )

            if df is None or df.empty:
                return pd.DataFrame()

            # 标准化字段
            df = df.rename(columns={
                'ts_code': 'code',
                'trade_date': 'trade_date',
                'pre_close': 'pre_close',
                'change': 'change',
                'pct_chg': 'pct_chg',
                'vol': 'volume',
                'amount': 'amount',
                'turnover_rate': 'turnover_rate'
            })

            # 转换日期
            df['trade_date'] = pd.to_datetime(df['trade_date']).dt.date

            # 排序
            df = df.sort_values('trade_date')

            return df

        except Exception as e:
            logger.error(f"获取 {code} K线数据失败: {e}")
            return pd.DataFrame()

    async def get_financial_data(
        self,
        code: str,
        report_type: str = "annual"
    ) -> pd.DataFrame:
        """获取财务数据"""
        if not self._initialized:
            await self.initialize()

        try:
            # 获取利润表
            income = await asyncio.to_thread(
                self._api.income,
                ts_code=code,
                fields='ts_code,end_date,revenue,n_income,gross_margin'
            )

            # 获取资产负债表
            balance = await asyncio.to_thread(
                self._api.balancesheet,
                ts_code=code,
                fields='ts_code,end_date,total_assets,total_liab,total_hldr_eqy_inc_min_int'
            )

            # 获取财务指标
            indicator = await asyncio.to_thread(
                self._api.fina_indicator,
                ts_code=code,
                fields='ts_code,end_date,roe,roa,grossprofit_margin,netprofit_margin,'
                       'assets_turn,debt_to_assets,revenue_yoy,net_profit_yoy'
            )

            # 合并数据
            df = income.merge(balance, on=['ts_code', 'end_date'], how='outer')
            df = df.merge(indicator, on=['ts_code', 'end_date'], how='outer')

            # 标准化字段
            df = df.rename(columns={
                'ts_code': 'code',
                'end_date': 'report_period',
                'n_income': 'net_profit',
                'total_hldr_eqy_inc_min_int': 'total_equity',
                'grossprofit_margin': 'gross_margin',
                'netprofit_margin': 'net_margin',
                'assets_turn': 'asset_turnover',
                'debt_to_assets': 'debt_ratio'
            })

            # 转换日期
            df['report_period'] = pd.to_datetime(df['report_period']).dt.date

            return df

        except Exception as e:
            logger.error(f"获取 {code} 财务数据失败: {e}")
            return pd.DataFrame()

    async def get_trade_calendar(
        self,
        start_date: date,
        end_date: date,
        exchange: str = "SSE"
    ) -> pd.DataFrame:
        """获取交易日历"""
        if not self._initialized:
            await self.initialize()

        try:
            df = await asyncio.to_thread(
                self._api.trade_cal,
                exchange=exchange,
                start_date=start_date.strftime("%Y%m%d"),
                end_date=end_date.strftime("%Y%m%d"),
                fields='cal_date,is_open,pretrade_date'
            )

            df['cal_date'] = pd.to_datetime(df['cal_date']).dt.date
            df['pretrade_date'] = pd.to_datetime(df['pretrade_date']).dt.date
            df['is_open'] = df['is_open'] == 1

            return df

        except Exception as e:
            logger.error(f"获取交易日历失败: {e}")
            return pd.DataFrame()
```

#### 2.3.3 AKShare数据获取器

**文件: `backend/data/fetchers/akshare.py`**

```python
"""
AKShare数据获取器 (免费备用数据源)
"""
import akshare as ak
import pandas as pd
from datetime import date, datetime
from typing import Optional
import asyncio
import logging

from .base import DataFetcherBase

logger = logging.getLogger(__name__)

class AKShareFetcher(DataFetcherBase):
    """AKShare数据获取器"""

    def __init__(self):
        super().__init__("akshare")

    async def initialize(self) -> bool:
        """初始化 - AKShare无需认证"""
        self._initialized = True
        logger.info("AKShare初始化成功")
        return True

    async def get_stock_list(self) -> pd.DataFrame:
        """获取A股股票列表"""
        try:
            # 获取沪A股列表
            sh_df = await asyncio.to_thread(ak.stock_info_sh_name_code)
            sh_df['market'] = 'SH'
            sh_df = sh_df.rename(columns={
                '证券代码': 'code',
                '证券简称': 'name',
                '上市日期': 'list_date'
            })

            # 获取深A股列表
            sz_df = await asyncio.to_thread(ak.stock_info_sz_name_code)
            sz_df['market'] = 'SZ'
            sz_df = sz_df.rename(columns={
                'A股代码': 'code',
                'A股简称': 'name',
                'A股上市日期': 'list_date'
            })

            # 合并
            df = pd.concat([sh_df[['code', 'name', 'market', 'list_date']],
                           sz_df[['code', 'name', 'market', 'list_date']]],
                          ignore_index=True)

            # 添加完整代码
            df['code'] = df.apply(
                lambda x: f"{x['code']}.SH" if x['market'] == 'SH' else f"{x['code']}.SZ",
                axis=1
            )

            df['status'] = 'ACTIVE'
            df['industry'] = None  # AKShare此接口不提供行业信息

            return df

        except Exception as e:
            logger.error(f"获取股票列表失败: {e}")
            return pd.DataFrame()

    async def get_daily_kline(
        self,
        code: str,
        start_date: date,
        end_date: date,
        adj: str = "qfq"
    ) -> pd.DataFrame:
        """获取日K线数据"""
        try:
            # 解析代码
            symbol = code.split('.')[0]

            # AKShare复权参数
            adjust_map = {
                'qfq': 'qfq',
                'hfq': 'hfq',
                None: ''
            }
            adjust = adjust_map.get(adj, '')

            df = await asyncio.to_thread(
                ak.stock_zh_a_hist,
                symbol=symbol,
                period='daily',
                start_date=start_date.strftime("%Y%m%d"),
                end_date=end_date.strftime("%Y%m%d"),
                adjust=adjust
            )

            if df is None or df.empty:
                return pd.DataFrame()

            # 标准化字段
            df = df.rename(columns={
                '日期': 'trade_date',
                '开盘': 'open',
                '最高': 'high',
                '最低': 'low',
                '收盘': 'close',
                '成交量': 'volume',
                '成交额': 'amount',
                '振幅': 'amplitude',
                '涨跌幅': 'pct_chg',
                '涨跌额': 'change',
                '换手率': 'turnover_rate'
            })

            df['code'] = code
            df['trade_date'] = pd.to_datetime(df['trade_date']).dt.date

            return df

        except Exception as e:
            logger.error(f"获取 {code} K线数据失败: {e}")
            return pd.DataFrame()

    async def get_financial_data(
        self,
        code: str,
        report_type: str = "annual"
    ) -> pd.DataFrame:
        """获取财务数据"""
        try:
            symbol = code.split('.')[0]

            # 获取利润表
            profit_df = await asyncio.to_thread(
                ak.stock_profit_sheet_by_report_em,
                symbol=symbol
            )

            # 获取资产负债表
            balance_df = await asyncio.to_thread(
                ak.stock_balance_sheet_by_report_em,
                symbol=symbol
            )

            # 获取财务指标
            indicator_df = await asyncio.to_thread(
                ak.stock_financial_analysis_indicator,
                symbol=symbol
            )

            # 合并处理 (根据实际返回格式调整)
            # ... 省略详细处理逻辑

            return pd.DataFrame()  # 返回处理后的数据

        except Exception as e:
            logger.error(f"获取 {code} 财务数据失败: {e}")
            return pd.DataFrame()

    async def get_realtime_quote(self, codes: list) -> pd.DataFrame:
        """获取实时行情"""
        try:
            df = await asyncio.to_thread(ak.stock_zh_a_spot_em)

            # 筛选指定股票
            symbols = [c.split('.')[0] for c in codes]
            df = df[df['代码'].isin(symbols)]

            # 标准化字段
            df = df.rename(columns={
                '代码': 'code',
                '名称': 'name',
                '最新价': 'price',
                '涨跌幅': 'pct_chg',
                '涨跌额': 'change',
                '成交量': 'volume',
                '成交额': 'amount',
                '今开': 'open',
                '最高': 'high',
                '最低': 'low',
                '昨收': 'pre_close'
            })

            return df

        except Exception as e:
            logger.error(f"获取实时行情失败: {e}")
            return pd.DataFrame()
```

---

### 2.4 FastAPI应用框架 (Step 4)

#### 2.4.1 应用入口

**文件: `backend/app/main.py`**

```python
"""
FastAPI应用入口
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging

from .config import get_settings
from .core.database import init_db, close_db
from .core.cache import init_cache, close_cache
from .api.v1 import stocks, ai, trading, backtest, websocket

settings = get_settings()
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("正在启动 ArcticQuant...")
    await init_db()
    await init_cache()
    logger.info("ArcticQuant 启动完成")

    yield

    # 关闭时执行
    logger.info("正在关闭 ArcticQuant...")
    await close_db()
    await close_cache()
    logger.info("ArcticQuant 已关闭")

# 创建应用实例
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="A股AI量化交易平台",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"未处理异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "内部服务器错误", "error": str(exc) if settings.DEBUG else None}
    )

# 注册路由
app.include_router(stocks.router, prefix="/api/v1/stocks", tags=["股票数据"])
app.include_router(ai.router, prefix="/api/v1/ai", tags=["AI服务"])
app.include_router(trading.router, prefix="/api/v1/trading", tags=["交易服务"])
app.include_router(backtest.router, prefix="/api/v1/backtest", tags=["回测服务"])
app.include_router(websocket.router, prefix="/api/v1/ws", tags=["WebSocket"])

# 健康检查
@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": settings.APP_VERSION}

@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/api/docs"
    }
```

#### 2.4.2 数据库连接管理

**文件: `backend/app/core/database.py`**

```python
"""
数据库连接管理
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from typing import AsyncGenerator
import logging

from ..config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)

# 创建异步引擎
engine = create_async_engine(
    settings.postgres_url,
    echo=settings.DEBUG,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True
)

# 创建会话工厂
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# 基类
Base = declarative_base()

async def init_db():
    """初始化数据库"""
    try:
        async with engine.begin() as conn:
            # 创建所有表
            await conn.run_sync(Base.metadata.create_all)
        logger.info("数据库初始化完成")
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        raise

async def close_db():
    """关闭数据库连接"""
    await engine.dispose()
    logger.info("数据库连接已关闭")

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """获取数据库会话"""
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
```

#### 2.4.3 股票数据API

**文件: `backend/app/api/v1/stocks.py`**

```python
"""
股票数据API路由
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List, Optional
from datetime import date, datetime
import pandas as pd

from ...core.database import get_db
from ...models.stock import StockInfo, DailyKline, FactorData
from ...schemas.stock import (
    StockInfoResponse,
    StockListResponse,
    KlineResponse,
    FactorResponse
)

router = APIRouter()

@router.get("/", response_model=StockListResponse)
async def get_stock_list(
    market: Optional[str] = Query(None, description="市场(SH/SZ/BJ)"),
    industry: Optional[str] = Query(None, description="行业"),
    status: str = Query("ACTIVE", description="状态"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db)
):
    """获取股票列表"""
    query = select(StockInfo).where(StockInfo.status == status)

    if market:
        query = query.where(StockInfo.market == market)
    if industry:
        query = query.where(StockInfo.industry == industry)

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    stocks = result.scalars().all()

    # 获取总数
    count_query = select(StockInfo).where(StockInfo.status == status)
    if market:
        count_query = count_query.where(StockInfo.market == market)
    count_result = await db.execute(count_query)
    total = len(count_result.scalars().all())

    return StockListResponse(
        total=total,
        items=[StockInfoResponse.model_validate(s) for s in stocks]
    )

@router.get("/{code}", response_model=StockInfoResponse)
async def get_stock_detail(
    code: str,
    db: AsyncSession = Depends(get_db)
):
    """获取股票详情"""
    result = await db.execute(
        select(StockInfo).where(StockInfo.code == code)
    )
    stock = result.scalar_one_or_none()

    if not stock:
        raise HTTPException(status_code=404, detail=f"股票 {code} 不存在")

    return StockInfoResponse.model_validate(stock)

@router.get("/{code}/kline", response_model=List[KlineResponse])
async def get_kline_data(
    code: str,
    start_date: date = Query(..., description="开始日期"),
    end_date: date = Query(..., description="结束日期"),
    db: AsyncSession = Depends(get_db)
):
    """获取K线数据"""
    result = await db.execute(
        select(DailyKline)
        .where(
            and_(
                DailyKline.code == code,
                DailyKline.trade_date >= start_date,
                DailyKline.trade_date <= end_date
            )
        )
        .order_by(DailyKline.trade_date)
    )
    klines = result.scalars().all()

    return [KlineResponse.model_validate(k) for k in klines]

@router.get("/{code}/factors", response_model=List[FactorResponse])
async def get_factor_data(
    code: str,
    trade_date: Optional[date] = Query(None, description="交易日期"),
    factor_names: Optional[List[str]] = Query(None, description="因子名称列表"),
    db: AsyncSession = Depends(get_db)
):
    """获取因子数据"""
    query = select(FactorData).where(FactorData.code == code)

    if trade_date:
        query = query.where(FactorData.trade_date == trade_date)
    if factor_names:
        query = query.where(FactorData.factor_name.in_(factor_names))

    query = query.order_by(FactorData.trade_date.desc(), FactorData.factor_name)

    result = await db.execute(query)
    factors = result.scalars().all()

    return [FactorResponse.model_validate(f) for f in factors]

@router.post("/sync")
async def sync_stock_data(
    codes: Optional[List[str]] = None,
    db: AsyncSession = Depends(get_db)
):
    """同步股票数据 (触发Celery任务)"""
    from ...tasks.data_tasks import sync_daily_kline

    task = sync_daily_kline.delay(codes)

    return {
        "task_id": task.id,
        "status": "submitted",
        "message": "数据同步任务已提交"
    }
```

---

## 3. Phase 2: AI模型开发

### 3.1 因子计算框架 (Step 5)

#### 3.1.1 因子基类

**文件: `backend/data/factors/base.py`**

```python
"""
因子计算基类
定义因子计算的标准接口和通用方法
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Union
import pandas as pd
import numpy as np
from datetime import date
import logging

logger = logging.getLogger(__name__)

class FactorBase(ABC):
    """因子基类"""

    def __init__(self, name: str, category: str):
        """
        初始化因子

        Args:
            name: 因子名称
            category: 因子类别 (value/growth/quality/momentum/volatility/liquidity/technical)
        """
        self.name = name
        self.category = category
        self._cache = {}

    @abstractmethod
    def compute(self, data: pd.DataFrame) -> pd.Series:
        """
        计算因子值

        Args:
            data: 输入数据DataFrame

        Returns:
            因子值Series, index为股票代码
        """
        pass

    def compute_batch(
        self,
        data: pd.DataFrame,
        trade_dates: List[date]
    ) -> pd.DataFrame:
        """
        批量计算多个日期的因子值

        Args:
            data: 包含历史数据的DataFrame
            trade_dates: 需要计算的交易日期列表

        Returns:
            DataFrame, columns=['code', 'trade_date', 'factor_value']
        """
        results = []
        for td in trade_dates:
            try:
                # 获取截止到该日期的数据
                date_data = data[data['trade_date'] <= td]
                factor_values = self.compute(date_data)

                if factor_values is not None and len(factor_values) > 0:
                    df = pd.DataFrame({
                        'code': factor_values.index,
                        'trade_date': td,
                        'factor_name': self.name,
                        'factor_value': factor_values.values
                    })
                    results.append(df)
            except Exception as e:
                logger.error(f"计算因子 {self.name} 在 {td} 失败: {e}")

        if results:
            return pd.concat(results, ignore_index=True)
        return pd.DataFrame()

    def normalize(
        self,
        values: pd.Series,
        method: str = "zscore",
        clip: float = 3.0
    ) -> pd.Series:
        """
        因子值标准化

        Args:
            values: 原始因子值
            method: 标准化方法 (zscore/minmax/rank)
            clip: 极值截断倍数

        Returns:
            标准化后的因子值
        """
        if values.empty:
            return values

        # 去除无效值
        valid_values = values.dropna()
        if len(valid_values) == 0:
            return values

        if method == "zscore":
            mean = valid_values.mean()
            std = valid_values.std()
            if std == 0:
                return pd.Series(0, index=values.index)
            normalized = (values - mean) / std
            # 极值截断
            normalized = normalized.clip(-clip, clip)

        elif method == "minmax":
            min_val = valid_values.min()
            max_val = valid_values.max()
            if max_val == min_val:
                return pd.Series(0.5, index=values.index)
            normalized = (values - min_val) / (max_val - min_val)

        elif method == "rank":
            normalized = values.rank(pct=True)

        else:
            raise ValueError(f"未知的标准化方法: {method}")

        return normalized

    def winsorize(self, values: pd.Series, pct: float = 0.01) -> pd.Series:
        """
        Winsorize处理 (缩尾)

        Args:
            values: 原始值
            pct: 缩尾百分比

        Returns:
            缩尾处理后的值
        """
        lower = values.quantile(pct)
        upper = values.quantile(1 - pct)
        return values.clip(lower, upper)

    def fill_missing(
        self,
        values: pd.Series,
        method: str = "median"
    ) -> pd.Series:
        """
        填充缺失值

        Args:
            values: 原始值
            method: 填充方法 (median/mean/zero)

        Returns:
            填充后的值
        """
        if method == "median":
            fill_value = values.median()
        elif method == "mean":
            fill_value = values.mean()
        elif method == "zero":
            fill_value = 0
        else:
            fill_value = values.median()

        return values.fillna(fill_value)


class FactorManager:
    """因子管理器"""

    def __init__(self):
        self._factors: Dict[str, FactorBase] = {}

    def register(self, factor: FactorBase):
        """注册因子"""
        self._factors[factor.name] = factor
        logger.info(f"注册因子: {factor.name} ({factor.category})")

    def get(self, name: str) -> Optional[FactorBase]:
        """获取因子"""
        return self._factors.get(name)

    def list_factors(self, category: Optional[str] = None) -> List[str]:
        """列出因子"""
        if category:
            return [name for name, f in self._factors.items() if f.category == category]
        return list(self._factors.keys())

    def compute_all(
        self,
        data: pd.DataFrame,
        factor_names: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """
        计算所有因子

        Args:
            data: 输入数据
            factor_names: 要计算的因子列表,None表示全部

        Returns:
            因子值DataFrame
        """
        names = factor_names or list(self._factors.keys())
        results = {}

        for name in names:
            factor = self._factors.get(name)
            if factor:
                try:
                    results[name] = factor.compute(data)
                except Exception as e:
                    logger.error(f"计算因子 {name} 失败: {e}")

        if results:
            return pd.DataFrame(results)
        return pd.DataFrame()


# 全局因子管理器实例
factor_manager = FactorManager()
```

#### 3.1.2 价值因子实现

**文件: `backend/data/factors/value.py`**

```python
"""
价值因子实现
"""
import pandas as pd
import numpy as np
from .base import FactorBase, factor_manager

class PETTMFactor(FactorBase):
    """市盈率TTM因子"""

    def __init__(self):
        super().__init__("PE_TTM", "value")

    def compute(self, data: pd.DataFrame) -> pd.Series:
        """
        计算PE_TTM因子
        PE_TTM = 市值 / 归母净利润TTM
        使用倒数,因为低PE是利好
        """
        # 获取最新数据
        latest = data.groupby('code').last()

        if 'pe_ttm' in latest.columns:
            pe = latest['pe_ttm']
        elif 'close' in latest.columns and 'net_profit_ttm' in latest.columns:
            # 计算PE
            pe = latest['close'] * latest['total_share'] / latest['net_profit_ttm']
        else:
            return pd.Series(dtype=float)

        # 使用倒数并标准化 (低PE为正向)
        valid_pe = pe[(pe > 0) & (pe < 1000)]  # 过滤异常值
        factor_values = 1 / valid_pe

        return self.normalize(self.winsorize(factor_values))


class PBFactor(FactorBase):
    """市净率因子"""

    def __init__(self):
        super().__init__("PB_LF", "value")

    def compute(self, data: pd.DataFrame) -> pd.Series:
        """计算PB因子"""
        latest = data.groupby('code').last()

        if 'pb' in latest.columns:
            pb = latest['pb']
        else:
            return pd.Series(dtype=float)

        valid_pb = pb[(pb > 0) & (pb < 100)]
        factor_values = 1 / valid_pb

        return self.normalize(self.winsorize(factor_values))


class DividendYieldFactor(FactorBase):
    """股息率因子"""

    def __init__(self):
        super().__init__("DIVIDEND_YIELD", "value")

    def compute(self, data: pd.DataFrame) -> pd.Series:
        """计算股息率因子"""
        latest = data.groupby('code').last()

        if 'dividend_yield' in latest.columns:
            dy = latest['dividend_yield']
        else:
            return pd.Series(dtype=float)

        # 股息率直接使用,高股息为正向
        factor_values = dy.clip(0, 20)  # 过滤异常值

        return self.normalize(self.winsorize(factor_values))


class EVEBITDAFactor(FactorBase):
    """企业价值倍数因子"""

    def __init__(self):
        super().__init__("EV_EBITDA", "value")

    def compute(self, data: pd.DataFrame) -> pd.Series:
        """
        计算EV/EBITDA因子
        EV = 市值 + 净负债
        """
        latest = data.groupby('code').last()

        required_cols = ['close', 'total_share', 'total_liab', 'cash', 'ebitda']
        if not all(col in latest.columns for col in required_cols):
            return pd.Series(dtype=float)

        market_cap = latest['close'] * latest['total_share']
        net_debt = latest['total_liab'] - latest['cash']
        ev = market_cap + net_debt
        ebitda = latest['ebitda']

        # 计算EV/EBITDA
        valid_mask = (ebitda > 0) & (ev > 0)
        ev_ebitda = pd.Series(np.nan, index=latest.index)
        ev_ebitda[valid_mask] = ev[valid_mask] / ebitda[valid_mask]

        # 使用倒数
        factor_values = 1 / ev_ebitda[(ev_ebitda > 0) & (ev_ebitda < 100)]

        return self.normalize(self.winsorize(factor_values))


# 注册价值因子
factor_manager.register(PETTMFactor())
factor_manager.register(PBFactor())
factor_manager.register(DividendYieldFactor())
factor_manager.register(EVEBITDAFactor())
```

#### 3.1.3 动量因子实现

**文件: `backend/data/factors/momentum.py`**

```python
"""
动量因子实现
"""
import pandas as pd
import numpy as np
from .base import FactorBase, factor_manager

class MomentumFactor(FactorBase):
    """动量因子基类"""

    def __init__(self, name: str, lookback_days: int):
        super().__init__(name, "momentum")
        self.lookback_days = lookback_days

    def compute(self, data: pd.DataFrame) -> pd.Series:
        """计算动量因子 = 过去N日收益率"""
        # 确保数据按日期排序
        data = data.sort_values(['code', 'trade_date'])

        # 计算N日收益率
        def calc_return(group):
            if len(group) < self.lookback_days:
                return np.nan
            start_price = group['close'].iloc[-self.lookback_days]
            end_price = group['close'].iloc[-1]
            if start_price > 0:
                return (end_price - start_price) / start_price
            return np.nan

        momentum = data.groupby('code').apply(calc_return)

        return self.normalize(self.winsorize(momentum))


class Momentum1MFactor(MomentumFactor):
    """1月动量"""
    def __init__(self):
        super().__init__("MOM_1M", 20)


class Momentum3MFactor(MomentumFactor):
    """3月动量"""
    def __init__(self):
        super().__init__("MOM_3M", 60)


class Momentum6MFactor(MomentumFactor):
    """6月动量"""
    def __init__(self):
        super().__init__("MOM_6M", 120)


class Momentum12MFactor(MomentumFactor):
    """12月动量"""
    def __init__(self):
        super().__init__("MOM_12M", 250)


class ReversalFactor(FactorBase):
    """短期反转因子"""

    def __init__(self):
        super().__init__("REVERSAL_5D", "momentum")

    def compute(self, data: pd.DataFrame) -> pd.Series:
        """计算5日反转因子 (短期超跌反弹)"""
        data = data.sort_values(['code', 'trade_date'])

        def calc_reversal(group):
            if len(group) < 5:
                return np.nan
            return -group['pct_chg'].iloc[-5:].sum()  # 负向,超跌为正

        reversal = data.groupby('code').apply(calc_reversal)

        return self.normalize(self.winsorize(reversal))


# 注册动量因子
factor_manager.register(Momentum1MFactor())
factor_manager.register(Momentum3MFactor())
factor_manager.register(Momentum6MFactor())
factor_manager.register(Momentum12MFactor())
factor_manager.register(ReversalFactor())
```

#### 3.1.4 技术因子实现

**文件: `backend/data/factors/technical.py`**

```python
"""
技术因子实现
"""
import pandas as pd
import numpy as np
from .base import FactorBase, factor_manager

class RSIFactor(FactorBase):
    """RSI因子"""

    def __init__(self, period: int = 14):
        super().__init__(f"RSI_{period}", "technical")
        self.period = period

    def compute(self, data: pd.DataFrame) -> pd.Series:
        """计算RSI因子"""
        data = data.sort_values(['code', 'trade_date'])

        def calc_rsi(group):
            if len(group) < self.period + 1:
                return np.nan

            close = group['close']
            delta = close.diff()

            gain = delta.where(delta > 0, 0)
            loss = (-delta).where(delta < 0, 0)

            avg_gain = gain.rolling(self.period).mean().iloc[-1]
            avg_loss = loss.rolling(self.period).mean().iloc[-1]

            if avg_loss == 0:
                return 100
            rs = avg_gain / avg_loss
            return 100 - (100 / (1 + rs))

        rsi = data.groupby('code').apply(calc_rsi)

        # RSI标准化: 50为中性,低于30超卖(看涨),高于70超买(看跌)
        # 转换为: 超卖为正,超买为负
        factor_values = 50 - rsi

        return self.normalize(factor_values)


class MACDFactor(FactorBase):
    """MACD因子"""

    def __init__(self):
        super().__init__("MACD_DIFF", "technical")

    def compute(self, data: pd.DataFrame) -> pd.Series:
        """计算MACD DIFF因子"""
        data = data.sort_values(['code', 'trade_date'])

        def calc_macd(group):
            if len(group) < 26:
                return np.nan

            close = group['close']
            ema12 = close.ewm(span=12, adjust=False).mean()
            ema26 = close.ewm(span=26, adjust=False).mean()
            dif = ema12 - ema26
            dea = dif.ewm(span=9, adjust=False).mean()

            # 返回DIFF与DEA的差值(柱状图)
            return (dif.iloc[-1] - dea.iloc[-1]) / close.iloc[-1] * 100

        macd = data.groupby('code').apply(calc_macd)

        return self.normalize(self.winsorize(macd))


class BollingerFactor(FactorBase):
    """布林带位置因子"""

    def __init__(self, period: int = 20):
        super().__init__("BOLLINGER_POS", "technical")
        self.period = period

    def compute(self, data: pd.DataFrame) -> pd.Series:
        """计算布林带位置因子 (当前价格在布林带中的相对位置)"""
        data = data.sort_values(['code', 'trade_date'])

        def calc_boll_pos(group):
            if len(group) < self.period:
                return np.nan

            close = group['close']
            ma = close.rolling(self.period).mean()
            std = close.rolling(self.period).std()

            upper = ma + 2 * std
            lower = ma - 2 * std

            current_close = close.iloc[-1]
            current_upper = upper.iloc[-1]
            current_lower = lower.iloc[-1]

            if current_upper == current_lower:
                return 0.5

            # 归一化到0-1, 接近下轨为0, 接近上轨为1
            pos = (current_close - current_lower) / (current_upper - current_lower)
            return pos

        boll_pos = data.groupby('code').apply(calc_boll_pos)

        # 转换: 接近下轨为正(超卖看涨), 接近上轨为负(超买看跌)
        factor_values = 0.5 - boll_pos

        return self.normalize(factor_values)


class MACrossFactor(FactorBase):
    """均线交叉因子"""

    def __init__(self):
        super().__init__("MA_CROSS", "technical")

    def compute(self, data: pd.DataFrame) -> pd.Series:
        """计算均线交叉因子"""
        data = data.sort_values(['code', 'trade_date'])

        def calc_ma_cross(group):
            if len(group) < 60:
                return np.nan

            close = group['close']
            ma5 = close.rolling(5).mean()
            ma20 = close.rolling(20).mean()
            ma60 = close.rolling(60).mean()

            # 计算均线排列状态
            score = 0
            if ma5.iloc[-1] > ma20.iloc[-1]:
                score += 1
            if ma20.iloc[-1] > ma60.iloc[-1]:
                score += 1
            if close.iloc[-1] > ma5.iloc[-1]:
                score += 1

            # 检查金叉/死叉
            if len(group) >= 2:
                if ma5.iloc[-2] < ma20.iloc[-2] and ma5.iloc[-1] > ma20.iloc[-1]:
                    score += 2  # 金叉
                elif ma5.iloc[-2] > ma20.iloc[-2] and ma5.iloc[-1] < ma20.iloc[-1]:
                    score -= 2  # 死叉

            return score

        ma_cross = data.groupby('code').apply(calc_ma_cross)

        return self.normalize(ma_cross)


# 注册技术因子
factor_manager.register(RSIFactor(14))
factor_manager.register(MACDFactor())
factor_manager.register(BollingerFactor(20))
factor_manager.register(MACrossFactor())
```

---

### 3.2 XGBoost多因子模型 (Step 6)

#### 3.2.1 模型定义

**文件: `backend/ai/xgboost/model.py`**

```python
"""
XGBoost多因子选股模型
"""
import xgboost as xgb
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from datetime import date
import pickle
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class XGBoostFactorModel:
    """XGBoost多因子选股模型"""

    def __init__(self, config: Optional[Dict] = None):
        """
        初始化模型

        Args:
            config: 模型配置
        """
        self.config = config or self._default_config()
        self.model: Optional[xgb.XGBClassifier] = None
        self.feature_names: List[str] = []
        self.feature_importance: Optional[pd.DataFrame] = None
        self._is_trained = False

    def _default_config(self) -> Dict:
        """默认配置"""
        return {
            "n_estimators": 500,
            "max_depth": 6,
            "learning_rate": 0.05,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "objective": "binary:logistic",
            "eval_metric": "auc",
            "early_stopping_rounds": 50,
            "random_state": 42,
            "n_jobs": -1,
            "use_label_encoder": False
        }

    def prepare_features(
        self,
        factor_data: pd.DataFrame,
        return_data: pd.DataFrame,
        forward_days: int = 5,
        return_threshold: float = 0.02
    ) -> Tuple[pd.DataFrame, pd.Series]:
        """
        准备训练数据

        Args:
            factor_data: 因子数据 (wide format: code, trade_date, factor1, factor2, ...)
            return_data: 收益数据 (code, trade_date, close)
            forward_days: 未来收益天数
            return_threshold: 收益阈值 (用于生成标签)

        Returns:
            (特征矩阵, 标签序列)
        """
        # 计算未来N日收益率
        return_data = return_data.sort_values(['code', 'trade_date'])
        return_data['future_return'] = return_data.groupby('code')['close'].transform(
            lambda x: x.shift(-forward_days) / x - 1
        )

        # 合并因子和收益数据
        merged = factor_data.merge(
            return_data[['code', 'trade_date', 'future_return']],
            on=['code', 'trade_date'],
            how='inner'
        )

        # 去除缺失值
        merged = merged.dropna()

        # 生成标签: 未来收益 > 阈值 为正类
        y = (merged['future_return'] > return_threshold).astype(int)

        # 特征矩阵 (排除非特征列)
        exclude_cols = ['code', 'trade_date', 'future_return']
        feature_cols = [col for col in merged.columns if col not in exclude_cols]
        X = merged[feature_cols]

        self.feature_names = feature_cols

        return X, y

    def train(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        X_val: Optional[pd.DataFrame] = None,
        y_val: Optional[pd.Series] = None
    ) -> Dict:
        """
        训练模型

        Args:
            X: 训练特征
            y: 训练标签
            X_val: 验证特征
            y_val: 验证标签

        Returns:
            训练结果字典
        """
        logger.info(f"开始训练XGBoost模型, 样本数: {len(X)}, 特征数: {len(X.columns)}")

        # 创建模型
        self.model = xgb.XGBClassifier(**self.config)

        # 准备评估集
        eval_set = [(X, y)]
        if X_val is not None and y_val is not None:
            eval_set.append((X_val, y_val))

        # 训练
        self.model.fit(
            X, y,
            eval_set=eval_set,
            verbose=100
        )

        self._is_trained = True

        # 计算特征重要性
        self.feature_importance = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)

        # 返回训练结果
        results = {
            "n_samples": len(X),
            "n_features": len(X.columns),
            "best_iteration": self.model.best_iteration if hasattr(self.model, 'best_iteration') else self.config['n_estimators'],
            "feature_importance": self.feature_importance.head(20).to_dict('records')
        }

        logger.info(f"模型训练完成, best_iteration: {results['best_iteration']}")

        return results

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """
        预测概率

        Args:
            X: 特征矩阵

        Returns:
            正类概率数组
        """
        if not self._is_trained:
            raise ValueError("模型尚未训练")

        return self.model.predict_proba(X)[:, 1]

    def score_stocks(
        self,
        factor_data: pd.DataFrame,
        trade_date: date
    ) -> pd.DataFrame:
        """
        对股票进行评分

        Args:
            factor_data: 因子数据
            trade_date: 交易日期

        Returns:
            评分结果 DataFrame (code, score, rank)
        """
        if not self._is_trained:
            raise ValueError("模型尚未训练")

        # 获取指定日期的因子数据
        date_data = factor_data[factor_data['trade_date'] == trade_date]

        if date_data.empty:
            logger.warning(f"没有 {trade_date} 的因子数据")
            return pd.DataFrame()

        # 准备特征
        X = date_data[self.feature_names]

        # 填充缺失值
        X = X.fillna(X.median())

        # 预测评分
        scores = self.predict(X)

        # 构建结果
        result = pd.DataFrame({
            'code': date_data['code'].values,
            'trade_date': trade_date,
            'score': scores,
            'rank': pd.Series(scores).rank(ascending=False, pct=True).values
        })

        return result.sort_values('score', ascending=False)

    def save(self, path: str):
        """保存模型"""
        model_data = {
            'model': self.model,
            'config': self.config,
            'feature_names': self.feature_names,
            'feature_importance': self.feature_importance
        }
        with open(path, 'wb') as f:
            pickle.dump(model_data, f)
        logger.info(f"模型已保存至 {path}")

    def load(self, path: str):
        """加载模型"""
        with open(path, 'rb') as f:
            model_data = pickle.load(f)
        self.model = model_data['model']
        self.config = model_data['config']
        self.feature_names = model_data['feature_names']
        self.feature_importance = model_data['feature_importance']
        self._is_trained = True
        logger.info(f"模型已从 {path} 加载")
```

#### 3.2.2 模型训练器

**文件: `backend/ai/xgboost/trainer.py`**

```python
"""
XGBoost模型训练器
"""
import pandas as pd
import numpy as np
from datetime import date, timedelta
from typing import Dict, List, Optional, Tuple
from sklearn.model_selection import TimeSeriesSplit, GridSearchCV
from sklearn.metrics import roc_auc_score, accuracy_score, precision_score, recall_score
import logging

from .model import XGBoostFactorModel
from backend.data.factors.base import factor_manager

logger = logging.getLogger(__name__)

class XGBoostTrainer:
    """XGBoost模型训练器"""

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.model: Optional[XGBoostFactorModel] = None
        self.metrics: Dict = {}

    async def prepare_training_data(
        self,
        start_date: date,
        end_date: date,
        factor_names: Optional[List[str]] = None
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        准备训练数据

        Args:
            start_date: 开始日期
            end_date: 结束日期
            factor_names: 因子列表

        Returns:
            (因子数据, K线数据)
        """
        # 从数据库获取数据
        # 这里假设有数据服务可用
        from backend.app.services.data_service import DataService
        data_service = DataService()

        # 获取因子数据
        factor_data = await data_service.get_factor_data(
            start_date=start_date,
            end_date=end_date,
            factor_names=factor_names or factor_manager.list_factors()
        )

        # 获取K线数据 (用于计算未来收益)
        kline_data = await data_service.get_daily_kline(
            start_date=start_date,
            end_date=end_date + timedelta(days=30)  # 多取30天用于计算未来收益
        )

        return factor_data, kline_data

    def train(
        self,
        factor_data: pd.DataFrame,
        kline_data: pd.DataFrame,
        train_ratio: float = 0.8,
        forward_days: int = 5,
        return_threshold: float = 0.02
    ) -> Dict:
        """
        训练模型

        Args:
            factor_data: 因子数据
            kline_data: K线数据
            train_ratio: 训练集比例
            forward_days: 未来收益天数
            return_threshold: 收益阈值

        Returns:
            训练结果
        """
        logger.info("开始训练XGBoost模型...")

        # 创建模型
        self.model = XGBoostFactorModel(self.config)

        # 准备特征和标签
        X, y = self.model.prepare_features(
            factor_data,
            kline_data,
            forward_days=forward_days,
            return_threshold=return_threshold
        )

        logger.info(f"样本数: {len(X)}, 正样本比例: {y.mean():.2%}")

        # 按时间划分训练集和验证集
        split_idx = int(len(X) * train_ratio)
        X_train, X_val = X.iloc[:split_idx], X.iloc[split_idx:]
        y_train, y_val = y.iloc[:split_idx], y.iloc[split_idx:]

        # 训练
        train_result = self.model.train(X_train, y_train, X_val, y_val)

        # 评估
        self.metrics = self._evaluate(X_val, y_val)
        train_result['metrics'] = self.metrics

        logger.info(f"训练完成, AUC: {self.metrics['auc']:.4f}")

        return train_result

    def _evaluate(self, X: pd.DataFrame, y: pd.Series) -> Dict:
        """评估模型"""
        y_pred_proba = self.model.predict(X)
        y_pred = (y_pred_proba > 0.5).astype(int)

        return {
            'auc': roc_auc_score(y, y_pred_proba),
            'accuracy': accuracy_score(y, y_pred),
            'precision': precision_score(y, y_pred, zero_division=0),
            'recall': recall_score(y, y_pred, zero_division=0),
            'samples': len(y),
            'positive_rate': y.mean()
        }

    def cross_validate(
        self,
        factor_data: pd.DataFrame,
        kline_data: pd.DataFrame,
        n_splits: int = 5
    ) -> Dict:
        """
        时序交叉验证

        Args:
            factor_data: 因子数据
            kline_data: K线数据
            n_splits: 折数

        Returns:
            交叉验证结果
        """
        model = XGBoostFactorModel(self.config)
        X, y = model.prepare_features(factor_data, kline_data)

        tscv = TimeSeriesSplit(n_splits=n_splits)
        metrics_list = []

        for i, (train_idx, val_idx) in enumerate(tscv.split(X)):
            logger.info(f"交叉验证 Fold {i+1}/{n_splits}")

            X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
            y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]

            fold_model = XGBoostFactorModel(self.config)
            fold_model.feature_names = model.feature_names
            fold_model.train(X_train, y_train)

            y_pred_proba = fold_model.predict(X_val)
            auc = roc_auc_score(y_val, y_pred_proba)
            metrics_list.append({'fold': i+1, 'auc': auc})

            logger.info(f"Fold {i+1} AUC: {auc:.4f}")

        avg_auc = np.mean([m['auc'] for m in metrics_list])
        std_auc = np.std([m['auc'] for m in metrics_list])

        return {
            'folds': metrics_list,
            'avg_auc': avg_auc,
            'std_auc': std_auc
        }

    def hyperparameter_search(
        self,
        factor_data: pd.DataFrame,
        kline_data: pd.DataFrame,
        param_grid: Optional[Dict] = None
    ) -> Dict:
        """
        超参数搜索

        Args:
            factor_data: 因子数据
            kline_data: K线数据
            param_grid: 参数网格

        Returns:
            最优参数
        """
        if param_grid is None:
            param_grid = {
                'max_depth': [4, 5, 6, 7],
                'learning_rate': [0.01, 0.05, 0.1],
                'n_estimators': [200, 300, 500],
                'subsample': [0.7, 0.8, 0.9]
            }

        model = XGBoostFactorModel(self.config)
        X, y = model.prepare_features(factor_data, kline_data)

        tscv = TimeSeriesSplit(n_splits=3)

        import xgboost as xgb
        base_model = xgb.XGBClassifier(
            objective='binary:logistic',
            use_label_encoder=False,
            eval_metric='auc'
        )

        grid_search = GridSearchCV(
            base_model,
            param_grid,
            cv=tscv,
            scoring='roc_auc',
            verbose=1,
            n_jobs=-1
        )

        grid_search.fit(X, y)

        return {
            'best_params': grid_search.best_params_,
            'best_score': grid_search.best_score_,
            'cv_results': pd.DataFrame(grid_search.cv_results_).to_dict('records')
        }
```

---

### 3.3 LSTM趋势分类模型 (Step 7)

#### 3.3.1 数据集定义

**文件: `backend/ai/lstm/dataset.py`**

```python
"""
LSTM数据集定义
"""
import torch
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
from typing import List, Tuple, Optional
from sklearn.preprocessing import StandardScaler
import logging

logger = logging.getLogger(__name__)

class StockSequenceDataset(Dataset):
    """股票序列数据集"""

    def __init__(
        self,
        data: pd.DataFrame,
        sequence_length: int = 60,
        feature_columns: Optional[List[str]] = None,
        label_column: str = 'label',
        scaler: Optional[StandardScaler] = None
    ):
        """
        初始化数据集

        Args:
            data: 输入数据 (需要按code和trade_date排序)
            sequence_length: 序列长度
            feature_columns: 特征列
            label_column: 标签列
            scaler: 标准化器
        """
        self.sequence_length = sequence_length
        self.feature_columns = feature_columns or self._default_features()
        self.label_column = label_column

        # 标准化
        self.scaler = scaler or StandardScaler()
        self.data = data.copy()

        # 准备序列数据
        self.sequences, self.labels, self.codes, self.dates = self._prepare_sequences()

    def _default_features(self) -> List[str]:
        """默认特征列"""
        return [
            # 基础行情
            'open', 'high', 'low', 'close', 'volume',
            # 移动平均
            'ma5', 'ma10', 'ma20', 'ma60',
            # 技术指标
            'rsi', 'macd', 'macd_signal', 'macd_hist',
            'boll_upper', 'boll_mid', 'boll_lower',
            'atr', 'cci', 'willr',
            # 衍生特征
            'return_1d', 'return_5d', 'volume_ratio',
            'price_position', 'gap'
        ]

    def _prepare_sequences(self) -> Tuple[np.ndarray, np.ndarray, List, List]:
        """准备序列数据"""
        sequences = []
        labels = []
        codes = []
        dates = []

        # 按股票分组
        for code, group in self.data.groupby('code'):
            group = group.sort_values('trade_date')

            # 确保有足够的数据
            if len(group) < self.sequence_length + 1:
                continue

            # 获取特征数据
            features = group[self.feature_columns].values

            # 标准化
            if not hasattr(self.scaler, 'mean_'):
                self.scaler.fit(features)
            features_scaled = self.scaler.transform(features)

            # 生成序列
            for i in range(len(group) - self.sequence_length):
                seq = features_scaled[i:i + self.sequence_length]
                label = group[self.label_column].iloc[i + self.sequence_length]

                if not np.isnan(label):
                    sequences.append(seq)
                    labels.append(int(label))
                    codes.append(code)
                    dates.append(group['trade_date'].iloc[i + self.sequence_length])

        return (
            np.array(sequences, dtype=np.float32),
            np.array(labels, dtype=np.int64),
            codes,
            dates
        )

    def __len__(self) -> int:
        return len(self.sequences)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor]:
        return (
            torch.tensor(self.sequences[idx], dtype=torch.float32),
            torch.tensor(self.labels[idx], dtype=torch.long)
        )


def create_labels(
    data: pd.DataFrame,
    forward_days: int = 5,
    up_threshold: float = 0.02,
    down_threshold: float = -0.02
) -> pd.DataFrame:
    """
    创建趋势标签

    Args:
        data: K线数据
        forward_days: 预测天数
        up_threshold: 上涨阈值
        down_threshold: 下跌阈值

    Returns:
        带标签的数据
    """
    data = data.sort_values(['code', 'trade_date'])

    # 计算未来收益
    data['future_return'] = data.groupby('code')['close'].transform(
        lambda x: x.shift(-forward_days) / x - 1
    )

    # 生成标签: 0-下跌, 1-震荡, 2-上涨
    def get_label(ret):
        if pd.isna(ret):
            return np.nan
        if ret > up_threshold:
            return 2
        elif ret < down_threshold:
            return 0
        else:
            return 1

    data['label'] = data['future_return'].apply(get_label)

    return data


def add_technical_features(data: pd.DataFrame) -> pd.DataFrame:
    """
    添加技术指标特征

    Args:
        data: K线数据

    Returns:
        带技术指标的数据
    """
    data = data.sort_values(['code', 'trade_date'])

    def calc_features(group):
        close = group['close']
        high = group['high']
        low = group['low']
        volume = group['volume']

        # 移动平均
        group['ma5'] = close.rolling(5).mean()
        group['ma10'] = close.rolling(10).mean()
        group['ma20'] = close.rolling(20).mean()
        group['ma60'] = close.rolling(60).mean()

        # RSI
        delta = close.diff()
        gain = delta.where(delta > 0, 0).rolling(14).mean()
        loss = (-delta).where(delta < 0, 0).rolling(14).mean()
        rs = gain / loss
        group['rsi'] = 100 - (100 / (1 + rs))

        # MACD
        ema12 = close.ewm(span=12, adjust=False).mean()
        ema26 = close.ewm(span=26, adjust=False).mean()
        group['macd'] = ema12 - ema26
        group['macd_signal'] = group['macd'].ewm(span=9, adjust=False).mean()
        group['macd_hist'] = group['macd'] - group['macd_signal']

        # 布林带
        group['boll_mid'] = close.rolling(20).mean()
        std = close.rolling(20).std()
        group['boll_upper'] = group['boll_mid'] + 2 * std
        group['boll_lower'] = group['boll_mid'] - 2 * std

        # ATR
        tr = pd.concat([
            high - low,
            abs(high - close.shift(1)),
            abs(low - close.shift(1))
        ], axis=1).max(axis=1)
        group['atr'] = tr.rolling(14).mean()

        # CCI
        tp = (high + low + close) / 3
        ma_tp = tp.rolling(20).mean()
        md = tp.rolling(20).apply(lambda x: abs(x - x.mean()).mean())
        group['cci'] = (tp - ma_tp) / (0.015 * md)

        # Williams %R
        highest_high = high.rolling(14).max()
        lowest_low = low.rolling(14).min()
        group['willr'] = -100 * (highest_high - close) / (highest_high - lowest_low)

        # 收益率
        group['return_1d'] = close.pct_change(1)
        group['return_5d'] = close.pct_change(5)

        # 量比
        group['volume_ratio'] = volume / volume.rolling(20).mean()

        # 价格位置 (相对于60日高低点)
        highest_60 = high.rolling(60).max()
        lowest_60 = low.rolling(60).min()
        group['price_position'] = (close - lowest_60) / (highest_60 - lowest_60)

        # 跳空缺口
        group['gap'] = group['open'] / close.shift(1) - 1

        return group

    return data.groupby('code', group_keys=False).apply(calc_features)
```

#### 3.3.2 模型定义

**文件: `backend/ai/lstm/model.py`**

```python
"""
LSTM趋势预测模型
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Dict, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class Attention(nn.Module):
    """自注意力机制"""

    def __init__(self, hidden_size: int, num_heads: int = 4):
        super().__init__()
        self.num_heads = num_heads
        self.head_dim = hidden_size // num_heads

        self.query = nn.Linear(hidden_size, hidden_size)
        self.key = nn.Linear(hidden_size, hidden_size)
        self.value = nn.Linear(hidden_size, hidden_size)
        self.out = nn.Linear(hidden_size, hidden_size)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: (batch, seq_len, hidden_size)
        Returns:
            output: (batch, seq_len, hidden_size)
        """
        batch_size, seq_len, hidden_size = x.shape

        # 计算Q, K, V
        Q = self.query(x).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        K = self.key(x).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        V = self.value(x).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)

        # 注意力分数
        scores = torch.matmul(Q, K.transpose(-2, -1)) / (self.head_dim ** 0.5)
        attn_weights = F.softmax(scores, dim=-1)

        # 加权求和
        context = torch.matmul(attn_weights, V)
        context = context.transpose(1, 2).contiguous().view(batch_size, seq_len, hidden_size)

        return self.out(context)


class LSTMTrendClassifier(nn.Module):
    """LSTM趋势分类模型"""

    def __init__(
        self,
        input_size: int,
        hidden_sizes: Tuple[int, ...] = (128, 64),
        num_classes: int = 3,
        dropout: float = 0.3,
        bidirectional: bool = True,
        use_attention: bool = True,
        num_attention_heads: int = 4
    ):
        """
        初始化模型

        Args:
            input_size: 输入特征维度
            hidden_sizes: LSTM隐藏层大小
            num_classes: 分类数量 (0:下跌, 1:震荡, 2:上涨)
            dropout: Dropout比率
            bidirectional: 是否使用双向LSTM
            use_attention: 是否使用注意力机制
            num_attention_heads: 注意力头数
        """
        super().__init__()

        self.input_size = input_size
        self.hidden_sizes = hidden_sizes
        self.num_classes = num_classes
        self.bidirectional = bidirectional
        self.use_attention = use_attention
        self.num_directions = 2 if bidirectional else 1

        # LSTM层
        self.lstm_layers = nn.ModuleList()
        lstm_input_size = input_size

        for hidden_size in hidden_sizes:
            self.lstm_layers.append(
                nn.LSTM(
                    input_size=lstm_input_size,
                    hidden_size=hidden_size,
                    batch_first=True,
                    bidirectional=bidirectional,
                    dropout=dropout if len(hidden_sizes) > 1 else 0
                )
            )
            lstm_input_size = hidden_size * self.num_directions

        # 注意力层
        if use_attention:
            self.attention = Attention(
                hidden_size=hidden_sizes[-1] * self.num_directions,
                num_heads=num_attention_heads
            )

        # Dropout
        self.dropout = nn.Dropout(dropout)

        # 全连接层
        fc_input_size = hidden_sizes[-1] * self.num_directions
        self.fc1 = nn.Linear(fc_input_size, 64)
        self.fc2 = nn.Linear(64, 32)
        self.fc3 = nn.Linear(32, num_classes)

        # Layer Normalization
        self.layer_norm = nn.LayerNorm(fc_input_size)

    def forward(
        self,
        x: torch.Tensor,
        return_attention: bool = False
    ) -> Tuple[torch.Tensor, Optional[torch.Tensor]]:
        """
        前向传播

        Args:
            x: 输入张量 (batch, seq_len, input_size)
            return_attention: 是否返回注意力权重

        Returns:
            logits: (batch, num_classes)
            attention_weights: (batch, seq_len) if return_attention else None
        """
        # LSTM层
        for lstm in self.lstm_layers:
            x, _ = lstm(x)
            x = self.dropout(x)

        # 注意力层
        attn_weights = None
        if self.use_attention:
            x = self.attention(x)
            if return_attention:
                # 计算注意力权重 (简化版)
                attn_weights = torch.mean(x, dim=-1)
                attn_weights = F.softmax(attn_weights, dim=-1)

        # 取最后一个时间步
        x = x[:, -1, :]

        # Layer Normalization
        x = self.layer_norm(x)

        # 全连接层
        x = F.relu(self.fc1(x))
        x = self.dropout(x)
        x = F.relu(self.fc2(x))
        x = self.dropout(x)
        logits = self.fc3(x)

        return logits, attn_weights

    def predict_proba(self, x: torch.Tensor) -> torch.Tensor:
        """
        预测概率分布

        Args:
            x: 输入张量

        Returns:
            概率分布 (batch, num_classes)
        """
        self.eval()
        with torch.no_grad():
            logits, _ = self.forward(x)
            probs = F.softmax(logits, dim=-1)
        return probs

    def predict(self, x: torch.Tensor) -> torch.Tensor:
        """
        预测类别

        Args:
            x: 输入张量

        Returns:
            预测类别 (batch,)
        """
        probs = self.predict_proba(x)
        return torch.argmax(probs, dim=-1)
```

#### 3.3.3 模型训练器

**文件: `backend/ai/lstm/trainer.py`**

```python
"""
LSTM模型训练器
"""
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torch.optim import Adam
from torch.optim.lr_scheduler import ReduceLROnPlateau
import numpy as np
import pandas as pd
from typing import Dict, Optional, Tuple, List
from datetime import datetime
import logging
from pathlib import Path

from .model import LSTMTrendClassifier
from .dataset import StockSequenceDataset, create_labels, add_technical_features

logger = logging.getLogger(__name__)

class LSTMTrainer:
    """LSTM模型训练器"""

    def __init__(self, config: Optional[Dict] = None):
        """
        初始化训练器

        Args:
            config: 训练配置
        """
        self.config = config or self._default_config()
        self.model: Optional[LSTMTrendClassifier] = None
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.history: List[Dict] = []

    def _default_config(self) -> Dict:
        """默认配置"""
        return {
            'sequence_length': 60,
            'hidden_sizes': (128, 64),
            'dropout': 0.3,
            'bidirectional': True,
            'use_attention': True,
            'num_attention_heads': 4,
            'batch_size': 64,
            'epochs': 100,
            'learning_rate': 0.001,
            'patience': 10,
            'min_delta': 0.001,
            'forward_days': 5,
            'up_threshold': 0.02,
            'down_threshold': -0.02
        }

    def prepare_data(
        self,
        kline_data: pd.DataFrame,
        train_ratio: float = 0.8
    ) -> Tuple[DataLoader, DataLoader, StockSequenceDataset]:
        """
        准备训练数据

        Args:
            kline_data: K线数据
            train_ratio: 训练集比例

        Returns:
            (train_loader, val_loader, dataset)
        """
        logger.info("准备LSTM训练数据...")

        # 添加技术指标
        data = add_technical_features(kline_data)

        # 创建标签
        data = create_labels(
            data,
            forward_days=self.config['forward_days'],
            up_threshold=self.config['up_threshold'],
            down_threshold=self.config['down_threshold']
        )

        # 删除缺失值
        data = data.dropna()

        # 按时间划分
        unique_dates = sorted(data['trade_date'].unique())
        split_idx = int(len(unique_dates) * train_ratio)
        split_date = unique_dates[split_idx]

        train_data = data[data['trade_date'] < split_date]
        val_data = data[data['trade_date'] >= split_date]

        logger.info(f"训练集: {len(train_data)} 样本, 验证集: {len(val_data)} 样本")

        # 创建数据集
        train_dataset = StockSequenceDataset(
            train_data,
            sequence_length=self.config['sequence_length']
        )

        val_dataset = StockSequenceDataset(
            val_data,
            sequence_length=self.config['sequence_length'],
            scaler=train_dataset.scaler  # 使用训练集的scaler
        )

        # 创建DataLoader
        train_loader = DataLoader(
            train_dataset,
            batch_size=self.config['batch_size'],
            shuffle=True,
            num_workers=4
        )

        val_loader = DataLoader(
            val_dataset,
            batch_size=self.config['batch_size'],
            shuffle=False,
            num_workers=4
        )

        return train_loader, val_loader, train_dataset

    def train(
        self,
        train_loader: DataLoader,
        val_loader: DataLoader,
        input_size: int
    ) -> Dict:
        """
        训练模型

        Args:
            train_loader: 训练数据加载器
            val_loader: 验证数据加载器
            input_size: 输入特征维度

        Returns:
            训练结果
        """
        logger.info("开始训练LSTM模型...")

        # 创建模型
        self.model = LSTMTrendClassifier(
            input_size=input_size,
            hidden_sizes=self.config['hidden_sizes'],
            num_classes=3,
            dropout=self.config['dropout'],
            bidirectional=self.config['bidirectional'],
            use_attention=self.config['use_attention'],
            num_attention_heads=self.config['num_attention_heads']
        ).to(self.device)

        # 损失函数和优化器
        criterion = nn.CrossEntropyLoss()
        optimizer = Adam(self.model.parameters(), lr=self.config['learning_rate'])
        scheduler = ReduceLROnPlateau(
            optimizer,
            mode='min',
            factor=0.5,
            patience=5,
            min_lr=1e-6
        )

        # 早停
        best_val_loss = float('inf')
        patience_counter = 0
        best_model_state = None

        # 训练循环
        for epoch in range(self.config['epochs']):
            # 训练阶段
            self.model.train()
            train_loss = 0
            train_correct = 0
            train_total = 0

            for batch_x, batch_y in train_loader:
                batch_x = batch_x.to(self.device)
                batch_y = batch_y.to(self.device)

                optimizer.zero_grad()
                logits, _ = self.model(batch_x)
                loss = criterion(logits, batch_y)
                loss.backward()
                optimizer.step()

                train_loss += loss.item()
                _, predicted = torch.max(logits.data, 1)
                train_total += batch_y.size(0)
                train_correct += (predicted == batch_y).sum().item()

            train_loss /= len(train_loader)
            train_acc = train_correct / train_total

            # 验证阶段
            self.model.eval()
            val_loss = 0
            val_correct = 0
            val_total = 0

            with torch.no_grad():
                for batch_x, batch_y in val_loader:
                    batch_x = batch_x.to(self.device)
                    batch_y = batch_y.to(self.device)

                    logits, _ = self.model(batch_x)
                    loss = criterion(logits, batch_y)

                    val_loss += loss.item()
                    _, predicted = torch.max(logits.data, 1)
                    val_total += batch_y.size(0)
                    val_correct += (predicted == batch_y).sum().item()

            val_loss /= len(val_loader)
            val_acc = val_correct / val_total

            # 学习率调整
            scheduler.step(val_loss)

            # 记录历史
            self.history.append({
                'epoch': epoch + 1,
                'train_loss': train_loss,
                'train_acc': train_acc,
                'val_loss': val_loss,
                'val_acc': val_acc,
                'lr': optimizer.param_groups[0]['lr']
            })

            logger.info(
                f"Epoch {epoch+1}/{self.config['epochs']} - "
                f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.4f}, "
                f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.4f}"
            )

            # 早停检查
            if val_loss < best_val_loss - self.config['min_delta']:
                best_val_loss = val_loss
                patience_counter = 0
                best_model_state = self.model.state_dict().copy()
            else:
                patience_counter += 1
                if patience_counter >= self.config['patience']:
                    logger.info(f"早停触发于 Epoch {epoch+1}")
                    break

        # 恢复最佳模型
        if best_model_state:
            self.model.load_state_dict(best_model_state)

        return {
            'final_train_loss': train_loss,
            'final_val_loss': val_loss,
            'final_val_acc': val_acc,
            'best_val_loss': best_val_loss,
            'epochs_trained': epoch + 1,
            'history': self.history
        }

    def save_model(self, path: str):
        """保存模型"""
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'config': self.config,
            'history': self.history
        }, path)
        logger.info(f"模型已保存至 {path}")

    def load_model(self, path: str, input_size: int):
        """加载模型"""
        checkpoint = torch.load(path, map_location=self.device)
        self.config = checkpoint['config']
        self.history = checkpoint['history']

        self.model = LSTMTrendClassifier(
            input_size=input_size,
            hidden_sizes=self.config['hidden_sizes'],
            num_classes=3,
            dropout=self.config['dropout'],
            bidirectional=self.config['bidirectional'],
            use_attention=self.config['use_attention']
        ).to(self.device)

        self.model.load_state_dict(checkpoint['model_state_dict'])
        logger.info(f"模型已从 {path} 加载")
```

---

### 3.4 新闻情绪分析 (Step 8)

#### 3.4.1 文本预处理

**文件: `backend/ai/sentiment/preprocessor.py`**

```python
"""
新闻文本预处理
"""
import re
from typing import List, Optional
import jieba
import jieba.posseg as pseg
import logging

logger = logging.getLogger(__name__)

# 加载自定义词典
FINANCE_WORDS = [
    "利好", "利空", "涨停", "跌停", "牛市", "熊市",
    "业绩预增", "业绩预减", "高送转", "定向增发",
    "股权激励", "回购", "增持", "减持", "解禁",
    "重组", "并购", "借壳上市", "IPO", "退市"
]
for word in FINANCE_WORDS:
    jieba.add_word(word)


class TextPreprocessor:
    """文本预处理器"""

    def __init__(self):
        self.stopwords = self._load_stopwords()

    def _load_stopwords(self) -> set:
        """加载停用词"""
        # 基础停用词
        stopwords = {
            '的', '了', '在', '是', '我', '有', '和', '就',
            '不', '人', '都', '一', '一个', '上', '也', '很',
            '到', '说', '要', '去', '你', '会', '着', '没有',
            '看', '好', '自己', '这', '那', '它', '他', '她'
        }
        return stopwords

    def clean_text(self, text: str) -> str:
        """
        清洗文本

        Args:
            text: 原始文本

        Returns:
            清洗后的文本
        """
        if not text:
            return ""

        # 去除HTML标签
        text = re.sub(r'<[^>]+>', '', text)

        # 去除URL
        text = re.sub(r'http[s]?://\S+', '', text)

        # 去除特殊字符,保留中文、英文、数字
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s]', '', text)

        # 去除多余空格
        text = re.sub(r'\s+', ' ', text).strip()

        return text

    def segment(
        self,
        text: str,
        remove_stopwords: bool = True
    ) -> List[str]:
        """
        分词

        Args:
            text: 文本
            remove_stopwords: 是否去除停用词

        Returns:
            分词列表
        """
        words = jieba.lcut(text)

        if remove_stopwords:
            words = [w for w in words if w not in self.stopwords and len(w) > 1]

        return words

    def extract_entities(self, text: str) -> dict:
        """
        提取命名实体 (股票代码、公司名等)

        Args:
            text: 文本

        Returns:
            实体字典
        """
        entities = {
            'stock_codes': [],
            'company_names': [],
            'persons': [],
            'organizations': []
        }

        # 提取股票代码 (6位数字)
        codes = re.findall(r'\b[036]\d{5}\b', text)
        entities['stock_codes'] = list(set(codes))

        # 使用词性标注提取实体
        words = pseg.cut(text)
        for word, flag in words:
            if flag == 'nr':  # 人名
                entities['persons'].append(word)
            elif flag == 'nt':  # 机构名
                entities['organizations'].append(word)

        return entities

    def preprocess(self, text: str) -> dict:
        """
        完整预处理流程

        Args:
            text: 原始文本

        Returns:
            预处理结果
        """
        # 清洗
        cleaned = self.clean_text(text)

        # 分词
        words = self.segment(cleaned)

        # 实体提取
        entities = self.extract_entities(cleaned)

        return {
            'original': text,
            'cleaned': cleaned,
            'words': words,
            'entities': entities
        }
```

#### 3.4.2 情绪分析模型

**文件: `backend/ai/sentiment/analyzer.py`**

```python
"""
金融新闻情绪分析器
"""
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
import logging
from datetime import date, datetime

from .preprocessor import TextPreprocessor

logger = logging.getLogger(__name__)

# 情绪标签映射
SENTIMENT_LABELS = {
    0: "负面",
    1: "中性",
    2: "正面"
}

# 事件类型权重
EVENT_WEIGHTS = {
    "业绩预告": 1.5,
    "股权激励": 1.2,
    "增减持": 1.3,
    "重大合同": 1.4,
    "监管处罚": 1.8,
    "高管变动": 1.1,
    "分红送股": 1.2,
    "并购重组": 1.6,
    "定增": 1.3,
    "回购": 1.2
}


class SentimentAnalyzer:
    """金融情绪分析器"""

    def __init__(self, model_name: str = "ProsusAI/finbert"):
        """
        初始化情绪分析器

        Args:
            model_name: 预训练模型名称
        """
        self.model_name = model_name
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.tokenizer = None
        self.model = None
        self.preprocessor = TextPreprocessor()
        self._initialized = False

    def initialize(self):
        """初始化模型"""
        logger.info(f"加载情绪分析模型: {self.model_name}")
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(
                self.model_name
            ).to(self.device)
            self.model.eval()
            self._initialized = True
            logger.info("情绪分析模型加载完成")
        except Exception as e:
            logger.error(f"加载模型失败: {e}")
            raise

    def analyze_text(self, text: str) -> Dict:
        """
        分析单条文本的情绪

        Args:
            text: 输入文本

        Returns:
            情绪分析结果
        """
        if not self._initialized:
            self.initialize()

        # 预处理
        cleaned_text = self.preprocessor.clean_text(text)
        if not cleaned_text:
            return {
                'label': 'neutral',
                'score': 0.0,
                'probabilities': {'negative': 0.33, 'neutral': 0.34, 'positive': 0.33}
            }

        # 分词编码
        inputs = self.tokenizer(
            cleaned_text,
            return_tensors="pt",
            truncation=True,
            max_length=512,
            padding=True
        ).to(self.device)

        # 预测
        with torch.no_grad():
            outputs = self.model(**inputs)
            probs = torch.softmax(outputs.logits, dim=-1)[0].cpu().numpy()

        # 获取标签
        label_idx = np.argmax(probs)
        labels = ['negative', 'neutral', 'positive']
        label = labels[label_idx]

        # 计算情绪分数 (-1 到 1)
        score = probs[2] - probs[0]  # positive - negative

        return {
            'label': label,
            'score': float(score),
            'probabilities': {
                'negative': float(probs[0]),
                'neutral': float(probs[1]),
                'positive': float(probs[2])
            }
        }

    def analyze_batch(self, texts: List[str]) -> List[Dict]:
        """
        批量分析文本情绪

        Args:
            texts: 文本列表

        Returns:
            情绪分析结果列表
        """
        results = []
        for text in texts:
            result = self.analyze_text(text)
            results.append(result)
        return results

    def detect_event_type(self, text: str) -> Optional[str]:
        """
        检测新闻事件类型

        Args:
            text: 新闻文本

        Returns:
            事件类型
        """
        event_keywords = {
            "业绩预告": ["业绩预告", "业绩快报", "盈利预测", "业绩预增", "业绩预减", "业绩亏损"],
            "股权激励": ["股权激励", "限制性股票", "期权激励"],
            "增减持": ["增持", "减持", "大股东", "高管", "持股变动"],
            "重大合同": ["重大合同", "中标", "签约", "订单"],
            "监管处罚": ["处罚", "警告", "违规", "立案", "调查"],
            "高管变动": ["辞职", "离任", "任命", "换届"],
            "分红送股": ["分红", "派息", "送股", "转增"],
            "并购重组": ["重组", "并购", "收购", "资产注入"],
            "定增": ["定向增发", "定增", "非公开发行"],
            "回购": ["回购", "注销"]
        }

        for event_type, keywords in event_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    return event_type
        return None

    def calculate_stock_sentiment(
        self,
        news_list: List[Dict],
        stock_code: str,
        decay_days: int = 7
    ) -> Dict:
        """
        计算单只股票的综合情绪分数

        Args:
            news_list: 新闻列表 [{'text': str, 'date': date, 'source': str}, ...]
            stock_code: 股票代码
            decay_days: 情绪衰减天数

        Returns:
            综合情绪分析结果
        """
        if not news_list:
            return {
                'code': stock_code,
                'sentiment_score': 0.0,
                'news_count': 0,
                'positive_count': 0,
                'negative_count': 0,
                'details': []
            }

        today = date.today()
        weighted_scores = []
        details = []

        for news in news_list:
            # 分析情绪
            sentiment = self.analyze_text(news['text'])

            # 检测事件类型
            event_type = self.detect_event_type(news['text'])
            event_weight = EVENT_WEIGHTS.get(event_type, 1.0)

            # 时间衰减
            news_date = news.get('date', today)
            if isinstance(news_date, datetime):
                news_date = news_date.date()
            days_diff = (today - news_date).days
            time_weight = np.exp(-days_diff / decay_days)

            # 加权分数
            weighted_score = sentiment['score'] * event_weight * time_weight
            weighted_scores.append(weighted_score)

            details.append({
                'text': news['text'][:100],
                'date': str(news_date),
                'sentiment': sentiment['label'],
                'score': sentiment['score'],
                'event_type': event_type,
                'weighted_score': weighted_score
            })

        # 聚合
        final_score = np.mean(weighted_scores) if weighted_scores else 0.0

        positive_count = sum(1 for d in details if d['sentiment'] == 'positive')
        negative_count = sum(1 for d in details if d['sentiment'] == 'negative')

        return {
            'code': stock_code,
            'sentiment_score': float(final_score),
            'news_count': len(news_list),
            'positive_count': positive_count,
            'negative_count': negative_count,
            'neutral_count': len(news_list) - positive_count - negative_count,
            'details': details
        }
```

---

### 3.5 AI Agent系统 (Step 9)

#### 3.5.1 Agent基类

**文件: `backend/ai/agents/base.py`**

```python
"""
AI Agent基类
定义Agent的标准接口和通信协议
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum
import uuid
import logging

logger = logging.getLogger(__name__)

class MessageType(Enum):
    """消息类型"""
    SIGNAL = "signal"       # 交易信号
    REQUEST = "request"     # 请求
    RESPONSE = "response"   # 响应
    STATUS = "status"       # 状态更新
    ERROR = "error"         # 错误

class SignalType(Enum):
    """信号类型"""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"

@dataclass
class AgentMessage:
    """Agent间通信消息"""
    agent_id: str
    timestamp: datetime
    message_type: MessageType
    payload: Dict[str, Any]
    priority: int = 5
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict:
        return {
            'message_id': self.message_id,
            'agent_id': self.agent_id,
            'timestamp': self.timestamp.isoformat(),
            'message_type': self.message_type.value,
            'payload': self.payload,
            'priority': self.priority
        }

@dataclass
class TradingSignal:
    """交易信号"""
    code: str
    signal_type: SignalType
    score: float              # 0-1的评分
    confidence: float         # 0-1的置信度
    source_agent: str
    timestamp: datetime
    details: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict:
        return {
            'code': self.code,
            'signal_type': self.signal_type.value,
            'score': self.score,
            'confidence': self.confidence,
            'source_agent': self.source_agent,
            'timestamp': self.timestamp.isoformat(),
            'details': self.details
        }


class AgentBase(ABC):
    """Agent基类"""

    def __init__(self, agent_id: str, name: str):
        """
        初始化Agent

        Args:
            agent_id: Agent唯一标识
            name: Agent名称
        """
        self.agent_id = agent_id
        self.name = name
        self.is_active = False
        self._message_queue: List[AgentMessage] = []
        self._last_run_time: Optional[datetime] = None

    @abstractmethod
    async def analyze(self, stock_codes: List[str]) -> List[TradingSignal]:
        """
        分析股票并生成交易信号

        Args:
            stock_codes: 股票代码列表

        Returns:
            交易信号列表
        """
        pass

    @abstractmethod
    async def initialize(self) -> bool:
        """初始化Agent"""
        pass

    async def start(self):
        """启动Agent"""
        logger.info(f"启动Agent: {self.name} ({self.agent_id})")
        self.is_active = True
        await self.initialize()

    async def stop(self):
        """停止Agent"""
        logger.info(f"停止Agent: {self.name} ({self.agent_id})")
        self.is_active = False

    def send_message(self, message: AgentMessage):
        """发送消息"""
        self._message_queue.append(message)
        logger.debug(f"Agent {self.name} 发送消息: {message.message_type.value}")

    def receive_message(self) -> Optional[AgentMessage]:
        """接收消息"""
        if self._message_queue:
            return self._message_queue.pop(0)
        return None

    def create_signal(
        self,
        code: str,
        signal_type: SignalType,
        score: float,
        confidence: float,
        details: Optional[Dict] = None
    ) -> TradingSignal:
        """创建交易信号"""
        return TradingSignal(
            code=code,
            signal_type=signal_type,
            score=score,
            confidence=confidence,
            source_agent=self.agent_id,
            timestamp=datetime.now(),
            details=details or {}
        )

    def get_status(self) -> Dict:
        """获取Agent状态"""
        return {
            'agent_id': self.agent_id,
            'name': self.name,
            'is_active': self.is_active,
            'last_run_time': self._last_run_time.isoformat() if self._last_run_time else None,
            'pending_messages': len(self._message_queue)
        }
```

#### 3.5.2 多因子Agent

**文件: `backend/ai/agents/factor_agent.py`**

```python
"""
多因子选股Agent
"""
from typing import List, Dict, Optional
from datetime import date, datetime
import logging

from .base import AgentBase, TradingSignal, SignalType
from backend.ai.xgboost.model import XGBoostFactorModel

logger = logging.getLogger(__name__)

class FactorAgent(AgentBase):
    """多因子选股Agent"""

    def __init__(self, model_path: Optional[str] = None):
        super().__init__("factor_agent_001", "FactorAgent")
        self.model_path = model_path
        self.model: Optional[XGBoostFactorModel] = None
        self.buy_threshold = 0.7    # 买入阈值
        self.sell_threshold = 0.3   # 卖出阈值

    async def initialize(self) -> bool:
        """初始化Agent"""
        try:
            self.model = XGBoostFactorModel()
            if self.model_path:
                self.model.load(self.model_path)
                logger.info(f"FactorAgent 加载模型: {self.model_path}")
            return True
        except Exception as e:
            logger.error(f"FactorAgent 初始化失败: {e}")
            return False

    async def analyze(self, stock_codes: List[str]) -> List[TradingSignal]:
        """
        分析股票并生成交易信号

        Args:
            stock_codes: 股票代码列表

        Returns:
            交易信号列表
        """
        if not self.model or not self.model._is_trained:
            logger.warning("FactorAgent 模型未就绪")
            return []

        self._last_run_time = datetime.now()
        signals = []

        try:
            # 获取因子数据
            from backend.app.services.data_service import DataService
            data_service = DataService()

            today = date.today()
            factor_data = await data_service.get_factor_data(
                codes=stock_codes,
                trade_date=today
            )

            if factor_data.empty:
                logger.warning("没有可用的因子数据")
                return []

            # 模型评分
            scores_df = self.model.score_stocks(factor_data, today)

            for _, row in scores_df.iterrows():
                code = row['code']
                score = row['score']

                # 生成信号
                if score >= self.buy_threshold:
                    signal_type = SignalType.BUY
                    confidence = min(1.0, (score - self.buy_threshold) / (1 - self.buy_threshold) + 0.5)
                elif score <= self.sell_threshold:
                    signal_type = SignalType.SELL
                    confidence = min(1.0, (self.sell_threshold - score) / self.sell_threshold + 0.5)
                else:
                    signal_type = SignalType.HOLD
                    confidence = 0.5

                # 获取因子详情
                factor_details = self._get_factor_details(factor_data, code)

                signal = self.create_signal(
                    code=code,
                    signal_type=signal_type,
                    score=score,
                    confidence=confidence,
                    details={
                        'model_score': score,
                        'rank': row['rank'],
                        'factors': factor_details
                    }
                )
                signals.append(signal)

            logger.info(f"FactorAgent 生成 {len(signals)} 个信号")

        except Exception as e:
            logger.error(f"FactorAgent 分析失败: {e}")

        return signals

    def _get_factor_details(self, factor_data: pd.DataFrame, code: str) -> Dict:
        """获取因子详情"""
        code_data = factor_data[factor_data['code'] == code]
        if code_data.empty:
            return {}

        # 获取主要因子值
        details = {}
        important_factors = ['PE_TTM', 'PB_LF', 'ROE', 'MOM_1M', 'RSI_14']
        for factor in important_factors:
            if factor in code_data.columns:
                details[factor] = float(code_data[factor].iloc[0])

        return details
```

#### 3.5.3 共识决策引擎

**文件: `backend/ai/agents/consensus.py`**

```python
"""
共识决策引擎
综合多个Agent的信号生成最终交易决策
"""
from typing import List, Dict, Optional
from datetime import datetime
from collections import defaultdict
import numpy as np
import logging

from .base import TradingSignal, SignalType

logger = logging.getLogger(__name__)

class ConsensusEngine:
    """共识决策引擎"""

    def __init__(self, config: Optional[Dict] = None):
        """
        初始化共识引擎

        Args:
            config: 配置
        """
        self.config = config or self._default_config()

    def _default_config(self) -> Dict:
        """默认配置"""
        return {
            'voting_method': 'weighted',  # weighted | majority | unanimous
            'weights': {
                'factor_agent': 0.35,
                'lstm_agent': 0.35,
                'sentiment_agent': 0.30
            },
            'buy_threshold': 0.6,
            'sell_threshold': 0.4,
            'min_confidence': 0.5,
            'min_agents': 2  # 最少需要多少个Agent给出信号
        }

    def aggregate_signals(
        self,
        signals: List[TradingSignal]
    ) -> Dict[str, TradingSignal]:
        """
        聚合多个Agent的信号

        Args:
            signals: 来自不同Agent的信号列表

        Returns:
            按股票代码汇总的最终信号
        """
        # 按股票代码分组
        grouped = defaultdict(list)
        for signal in signals:
            grouped[signal.code].append(signal)

        final_signals = {}
        for code, code_signals in grouped.items():
            final_signal = self._compute_consensus(code, code_signals)
            if final_signal:
                final_signals[code] = final_signal

        return final_signals

    def _compute_consensus(
        self,
        code: str,
        signals: List[TradingSignal]
    ) -> Optional[TradingSignal]:
        """
        计算单只股票的共识信号

        Args:
            code: 股票代码
            signals: 该股票的所有信号

        Returns:
            共识信号
        """
        if len(signals) < self.config['min_agents']:
            logger.debug(f"{code}: Agent数量不足 ({len(signals)})")
            return None

        method = self.config['voting_method']

        if method == 'weighted':
            return self._weighted_consensus(code, signals)
        elif method == 'majority':
            return self._majority_consensus(code, signals)
        elif method == 'unanimous':
            return self._unanimous_consensus(code, signals)
        else:
            raise ValueError(f"未知的共识方法: {method}")

    def _weighted_consensus(
        self,
        code: str,
        signals: List[TradingSignal]
    ) -> Optional[TradingSignal]:
        """加权平均共识"""
        weights = self.config['weights']
        total_weight = 0
        weighted_score = 0
        details = {}

        for signal in signals:
            # 获取Agent权重
            agent_type = signal.source_agent.split('_')[0]
            weight = weights.get(f"{agent_type}_agent", 0.33)

            # 将信号类型转换为数值
            if signal.signal_type == SignalType.BUY:
                signal_value = signal.score
            elif signal.signal_type == SignalType.SELL:
                signal_value = -signal.score
            else:
                signal_value = 0.5 - abs(0.5 - signal.score)

            weighted_score += signal_value * weight * signal.confidence
            total_weight += weight * signal.confidence

            details[signal.source_agent] = {
                'signal_type': signal.signal_type.value,
                'score': signal.score,
                'confidence': signal.confidence
            }

        if total_weight == 0:
            return None

        final_score = weighted_score / total_weight

        # 归一化到0-1
        final_score = (final_score + 1) / 2

        # 确定信号类型
        if final_score >= self.config['buy_threshold']:
            signal_type = SignalType.BUY
        elif final_score <= self.config['sell_threshold']:
            signal_type = SignalType.SELL
        else:
            signal_type = SignalType.HOLD

        # 计算综合置信度
        avg_confidence = np.mean([s.confidence for s in signals])

        if avg_confidence < self.config['min_confidence']:
            logger.debug(f"{code}: 置信度不足 ({avg_confidence:.2f})")
            return None

        return TradingSignal(
            code=code,
            signal_type=signal_type,
            score=final_score,
            confidence=avg_confidence,
            source_agent='consensus_engine',
            timestamp=datetime.now(),
            details={
                'method': 'weighted',
                'agents': details,
                'num_agents': len(signals)
            }
        )

    def _majority_consensus(
        self,
        code: str,
        signals: List[TradingSignal]
    ) -> Optional[TradingSignal]:
        """多数投票共识"""
        votes = {
            SignalType.BUY: 0,
            SignalType.SELL: 0,
            SignalType.HOLD: 0
        }

        for signal in signals:
            votes[signal.signal_type] += 1

        # 找出票数最多的信号类型
        max_votes = max(votes.values())
        if max_votes < len(signals) / 2:
            return None  # 没有多数

        winning_type = max(votes, key=votes.get)

        # 计算得分 (该类型信号的平均得分)
        type_signals = [s for s in signals if s.signal_type == winning_type]
        avg_score = np.mean([s.score for s in type_signals])
        avg_confidence = np.mean([s.confidence for s in type_signals])

        return TradingSignal(
            code=code,
            signal_type=winning_type,
            score=avg_score,
            confidence=avg_confidence,
            source_agent='consensus_engine',
            timestamp=datetime.now(),
            details={
                'method': 'majority',
                'votes': {k.value: v for k, v in votes.items()},
                'num_agents': len(signals)
            }
        )

    def _unanimous_consensus(
        self,
        code: str,
        signals: List[TradingSignal]
    ) -> Optional[TradingSignal]:
        """一致同意共识"""
        signal_types = set(s.signal_type for s in signals)

        if len(signal_types) > 1:
            return None  # 不一致

        signal_type = signals[0].signal_type
        avg_score = np.mean([s.score for s in signals])
        avg_confidence = np.mean([s.confidence for s in signals])

        return TradingSignal(
            code=code,
            signal_type=signal_type,
            score=avg_score,
            confidence=avg_confidence,
            source_agent='consensus_engine',
            timestamp=datetime.now(),
            details={
                'method': 'unanimous',
                'num_agents': len(signals)
            }
        )
```

---

## 4. Phase 3: 交易系统开发

### 4.1 回测引擎 (Step 10)

#### 4.1.1 回测引擎核心

**文件: `backend/backtest/engine.py`**

```python
"""
回测引擎核心
事件驱动的回测框架
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Callable
from datetime import date, datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import logging

logger = logging.getLogger(__name__)

class EventType(Enum):
    """事件类型"""
    MARKET_DATA = "market_data"     # 行情数据
    SIGNAL = "signal"               # 交易信号
    ORDER = "order"                 # 订单
    FILL = "fill"                   # 成交
    PORTFOLIO = "portfolio"         # 组合更新

@dataclass
class Event:
    """事件基类"""
    event_type: EventType
    timestamp: datetime
    data: Dict

@dataclass
class BacktestConfig:
    """回测配置"""
    start_date: date
    end_date: date
    initial_capital: float = 1000000.0
    commission_rate: float = 0.0003      # 佣金万三
    stamp_duty_rate: float = 0.001       # 印花税千一(卖出)
    slippage: float = 0.001              # 滑点0.1%
    min_commission: float = 5.0          # 最低佣金5元
    benchmark: str = "000300.SH"         # 基准指数

@dataclass
class Position:
    """持仓"""
    code: str
    volume: int = 0
    cost_price: float = 0.0
    current_price: float = 0.0
    market_value: float = 0.0
    unrealized_pnl: float = 0.0

@dataclass
class Portfolio:
    """投资组合"""
    cash: float
    positions: Dict[str, Position] = field(default_factory=dict)
    total_value: float = 0.0
    daily_returns: List[float] = field(default_factory=list)
    nav_history: List[Dict] = field(default_factory=list)

    def update_value(self, prices: Dict[str, float]):
        """更新组合价值"""
        market_value = 0.0
        for code, pos in self.positions.items():
            if code in prices:
                pos.current_price = prices[code]
                pos.market_value = pos.volume * pos.current_price
                pos.unrealized_pnl = (pos.current_price - pos.cost_price) * pos.volume
                market_value += pos.market_value
        self.total_value = self.cash + market_value

class BacktestEngine:
    """回测引擎"""

    def __init__(self, config: BacktestConfig):
        """
        初始化回测引擎

        Args:
            config: 回测配置
        """
        self.config = config
        self.portfolio = Portfolio(cash=config.initial_capital)
        self.portfolio.total_value = config.initial_capital

        self.market_data: pd.DataFrame = None
        self.trade_dates: List[date] = []
        self.current_date: Optional[date] = None

        # 交易记录
        self.orders: List[Dict] = []
        self.trades: List[Dict] = []

        # 策略回调
        self._strategy_func: Optional[Callable] = None

        # 结果
        self.results: Dict = {}

    def load_data(self, kline_data: pd.DataFrame, benchmark_data: Optional[pd.DataFrame] = None):
        """
        加载行情数据

        Args:
            kline_data: K线数据 (code, trade_date, open, high, low, close, volume)
            benchmark_data: 基准数据
        """
        self.market_data = kline_data.copy()
        self.market_data['trade_date'] = pd.to_datetime(self.market_data['trade_date']).dt.date

        # 筛选日期范围
        mask = (
            (self.market_data['trade_date'] >= self.config.start_date) &
            (self.market_data['trade_date'] <= self.config.end_date)
        )
        self.market_data = self.market_data[mask]

        # 获取交易日列表
        self.trade_dates = sorted(self.market_data['trade_date'].unique())

        if benchmark_data is not None:
            self.benchmark_data = benchmark_data
        else:
            self.benchmark_data = None

        logger.info(f"加载数据完成, 交易日: {len(self.trade_dates)}, 股票数: {self.market_data['code'].nunique()}")

    def set_strategy(self, strategy_func: Callable):
        """
        设置策略函数

        Args:
            strategy_func: 策略函数, 签名: (engine, date, market_data) -> List[Order]
        """
        self._strategy_func = strategy_func

    def run(self) -> Dict:
        """
        运行回测

        Returns:
            回测结果
        """
        if self._strategy_func is None:
            raise ValueError("未设置策略函数")

        logger.info(f"开始回测: {self.config.start_date} - {self.config.end_date}")

        initial_nav = self.config.initial_capital

        for trade_date in self.trade_dates:
            self.current_date = trade_date

            # 获取当日行情
            day_data = self.market_data[self.market_data['trade_date'] == trade_date]
            prices = dict(zip(day_data['code'], day_data['close']))

            # 更新持仓价值
            self.portfolio.update_value(prices)

            # 执行策略
            orders = self._strategy_func(self, trade_date, day_data)

            # 处理订单
            if orders:
                for order in orders:
                    self._process_order(order, prices, day_data)

            # 记录净值
            nav = self.portfolio.total_value
            daily_return = (nav / initial_nav - 1) if len(self.portfolio.nav_history) == 0 else \
                          (nav / self.portfolio.nav_history[-1]['nav'] - 1)

            self.portfolio.daily_returns.append(daily_return)
            self.portfolio.nav_history.append({
                'date': trade_date,
                'nav': nav,
                'cash': self.portfolio.cash,
                'market_value': nav - self.portfolio.cash,
                'daily_return': daily_return
            })

        # 计算结果
        self.results = self._calculate_results()

        logger.info(f"回测完成, 总收益: {self.results['total_return']:.2%}, 夏普: {self.results['sharpe_ratio']:.2f}")

        return self.results

    def _process_order(self, order: Dict, prices: Dict[str, float], day_data: pd.DataFrame):
        """处理订单"""
        code = order['code']
        direction = order['direction']  # 'BUY' or 'SELL'
        volume = order['volume']

        if code not in prices:
            logger.warning(f"股票 {code} 无行情数据")
            return

        # 获取价格 (考虑滑点)
        price = prices[code]
        if direction == 'BUY':
            exec_price = price * (1 + self.config.slippage)
        else:
            exec_price = price * (1 - self.config.slippage)

        # 计算费用
        amount = exec_price * volume
        commission = max(amount * self.config.commission_rate, self.config.min_commission)

        if direction == 'SELL':
            stamp_duty = amount * self.config.stamp_duty_rate
        else:
            stamp_duty = 0

        total_cost = amount + commission + stamp_duty

        # 检查资金/持仓
        if direction == 'BUY':
            if self.portfolio.cash < total_cost:
                logger.warning(f"资金不足: 需要 {total_cost:.2f}, 可用 {self.portfolio.cash:.2f}")
                return
        else:
            pos = self.portfolio.positions.get(code)
            if not pos or pos.volume < volume:
                logger.warning(f"持仓不足: {code}")
                return

        # 执行交易
        if direction == 'BUY':
            self.portfolio.cash -= total_cost
            if code in self.portfolio.positions:
                pos = self.portfolio.positions[code]
                total_volume = pos.volume + volume
                pos.cost_price = (pos.cost_price * pos.volume + exec_price * volume) / total_volume
                pos.volume = total_volume
            else:
                self.portfolio.positions[code] = Position(
                    code=code,
                    volume=volume,
                    cost_price=exec_price,
                    current_price=exec_price,
                    market_value=amount
                )
        else:
            self.portfolio.cash += amount - commission - stamp_duty
            pos = self.portfolio.positions[code]
            pos.volume -= volume
            if pos.volume == 0:
                del self.portfolio.positions[code]

        # 记录交易
        self.trades.append({
            'date': self.current_date,
            'code': code,
            'direction': direction,
            'volume': volume,
            'price': exec_price,
            'amount': amount,
            'commission': commission,
            'stamp_duty': stamp_duty
        })

    def _calculate_results(self) -> Dict:
        """计算回测结果"""
        nav_df = pd.DataFrame(self.portfolio.nav_history)

        if nav_df.empty:
            return {}

        # 收益指标
        total_return = (nav_df['nav'].iloc[-1] / self.config.initial_capital) - 1
        annual_return = (1 + total_return) ** (252 / len(nav_df)) - 1

        # 风险指标
        daily_returns = nav_df['daily_return'].dropna()
        volatility = daily_returns.std() * np.sqrt(252)

        # 最大回撤
        nav_df['cummax'] = nav_df['nav'].cummax()
        nav_df['drawdown'] = (nav_df['nav'] - nav_df['cummax']) / nav_df['cummax']
        max_drawdown = abs(nav_df['drawdown'].min())

        # 夏普比率 (假设无风险利率为3%)
        risk_free_rate = 0.03
        excess_return = annual_return - risk_free_rate
        sharpe_ratio = excess_return / volatility if volatility > 0 else 0

        # 交易统计
        trades_df = pd.DataFrame(self.trades)
        if not trades_df.empty:
            total_trades = len(trades_df)
            buy_trades = len(trades_df[trades_df['direction'] == 'BUY'])
            sell_trades = len(trades_df[trades_df['direction'] == 'SELL'])
            total_commission = trades_df['commission'].sum() + trades_df['stamp_duty'].sum()
        else:
            total_trades = buy_trades = sell_trades = 0
            total_commission = 0

        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'volatility': volatility,
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'calmar_ratio': annual_return / max_drawdown if max_drawdown > 0 else 0,
            'total_trades': total_trades,
            'buy_trades': buy_trades,
            'sell_trades': sell_trades,
            'total_commission': total_commission,
            'final_value': nav_df['nav'].iloc[-1],
            'nav_history': nav_df.to_dict('records'),
            'trades': self.trades
        }

    def get_position(self, code: str) -> Optional[Position]:
        """获取持仓"""
        return self.portfolio.positions.get(code)

    def get_cash(self) -> float:
        """获取可用资金"""
        return self.portfolio.cash

    def get_total_value(self) -> float:
        """获取总资产"""
        return self.portfolio.total_value
```

#### 4.1.2 回测分析器

**文件: `backend/backtest/analyzer.py`**

```python
"""
回测结果分析器
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import date
import logging

logger = logging.getLogger(__name__)

class BacktestAnalyzer:
    """回测结果分析器"""

    def __init__(self, results: Dict):
        """
        初始化分析器

        Args:
            results: 回测结果
        """
        self.results = results
        self.nav_df = pd.DataFrame(results.get('nav_history', []))
        self.trades_df = pd.DataFrame(results.get('trades', []))

    def get_summary(self) -> Dict:
        """获取摘要统计"""
        return {
            '总收益率': f"{self.results.get('total_return', 0):.2%}",
            '年化收益率': f"{self.results.get('annual_return', 0):.2%}",
            '最大回撤': f"{self.results.get('max_drawdown', 0):.2%}",
            '夏普比率': f"{self.results.get('sharpe_ratio', 0):.2f}",
            '卡玛比率': f"{self.results.get('calmar_ratio', 0):.2f}",
            '波动率': f"{self.results.get('volatility', 0):.2%}",
            '交易次数': self.results.get('total_trades', 0),
            '总手续费': f"¥{self.results.get('total_commission', 0):,.2f}",
            '期末资产': f"¥{self.results.get('final_value', 0):,.2f}"
        }

    def get_monthly_returns(self) -> pd.DataFrame:
        """获取月度收益"""
        if self.nav_df.empty:
            return pd.DataFrame()

        self.nav_df['date'] = pd.to_datetime(self.nav_df['date'])
        monthly = self.nav_df.set_index('date')['nav'].resample('M').last()
        monthly_returns = monthly.pct_change().dropna()

        # 转换为月度表格
        returns_df = monthly_returns.to_frame('return')
        returns_df['year'] = returns_df.index.year
        returns_df['month'] = returns_df.index.month

        pivot = returns_df.pivot(index='year', columns='month', values='return')
        pivot.columns = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                        'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][:len(pivot.columns)]

        return pivot

    def get_trade_analysis(self) -> Dict:
        """交易分析"""
        if self.trades_df.empty:
            return {}

        # 计算每笔交易盈亏 (需要配对买卖)
        buy_trades = self.trades_df[self.trades_df['direction'] == 'BUY']
        sell_trades = self.trades_df[self.trades_df['direction'] == 'SELL']

        return {
            '买入次数': len(buy_trades),
            '卖出次数': len(sell_trades),
            '平均买入金额': buy_trades['amount'].mean() if len(buy_trades) > 0 else 0,
            '平均卖出金额': sell_trades['amount'].mean() if len(sell_trades) > 0 else 0,
            '总买入金额': buy_trades['amount'].sum(),
            '总卖出金额': sell_trades['amount'].sum()
        }

    def get_drawdown_analysis(self) -> Dict:
        """回撤分析"""
        if self.nav_df.empty:
            return {}

        nav = self.nav_df['nav']
        cummax = nav.cummax()
        drawdown = (nav - cummax) / cummax

        # 找最大回撤期间
        max_dd_idx = drawdown.idxmin()
        peak_idx = nav[:max_dd_idx + 1].idxmax()
        recovery_idx = None

        for i in range(max_dd_idx, len(nav)):
            if nav.iloc[i] >= cummax.iloc[max_dd_idx]:
                recovery_idx = i
                break

        return {
            '最大回撤': abs(drawdown.min()),
            '回撤开始日期': self.nav_df.iloc[peak_idx]['date'] if peak_idx else None,
            '回撤最深日期': self.nav_df.iloc[max_dd_idx]['date'],
            '回撤恢复日期': self.nav_df.iloc[recovery_idx]['date'] if recovery_idx else '未恢复',
            '平均回撤': abs(drawdown.mean()),
            '回撤次数': (drawdown < 0).sum()
        }

    def generate_report(self) -> str:
        """生成文本报告"""
        summary = self.get_summary()
        trade_analysis = self.get_trade_analysis()
        dd_analysis = self.get_drawdown_analysis()

        report = """
========================================
           回测分析报告
========================================

【收益概览】
"""
        for k, v in summary.items():
            report += f"  {k}: {v}\n"

        report += """
【交易统计】
"""
        for k, v in trade_analysis.items():
            if isinstance(v, float):
                report += f"  {k}: ¥{v:,.2f}\n"
            else:
                report += f"  {k}: {v}\n"

        report += """
【回撤分析】
"""
        for k, v in dd_analysis.items():
            if isinstance(v, float):
                report += f"  {k}: {v:.2%}\n"
            else:
                report += f"  {k}: {v}\n"

        return report
```

---

### 4.2 模拟交易引擎 (Step 11)

#### 4.2.1 模拟交易引擎

**文件: `backend/trading/engine/paper.py`**

```python
"""
模拟交易引擎
支持实时模拟交易
"""
import asyncio
from typing import Dict, List, Optional
from datetime import datetime, date
from decimal import Decimal
from enum import Enum
import uuid
import logging

logger = logging.getLogger(__name__)

class OrderStatus(Enum):
    """订单状态"""
    PENDING = "pending"
    SUBMITTED = "submitted"
    PARTIAL = "partial"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"

class OrderType(Enum):
    """订单类型"""
    LIMIT = "limit"
    MARKET = "market"

class Order:
    """订单"""

    def __init__(
        self,
        code: str,
        direction: str,
        price: float,
        volume: int,
        order_type: OrderType = OrderType.LIMIT
    ):
        self.order_id = str(uuid.uuid4())[:8]
        self.code = code
        self.direction = direction
        self.price = price
        self.volume = volume
        self.order_type = order_type
        self.status = OrderStatus.PENDING
        self.filled_volume = 0
        self.filled_amount = 0.0
        self.avg_price = 0.0
        self.commission = 0.0
        self.create_time = datetime.now()
        self.update_time = datetime.now()

class PaperTradingEngine:
    """模拟交易引擎"""

    def __init__(self, initial_capital: float = 1000000.0):
        """
        初始化模拟交易引擎

        Args:
            initial_capital: 初始资金
        """
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.positions: Dict[str, Dict] = {}
        self.orders: Dict[str, Order] = {}
        self.trades: List[Dict] = []

        # 费率设置
        self.commission_rate = 0.0003
        self.min_commission = 5.0
        self.stamp_duty_rate = 0.001

        # 行情数据
        self._quotes: Dict[str, Dict] = {}

        # 运行状态
        self.is_running = False

        logger.info(f"模拟交易引擎初始化, 初始资金: {initial_capital:,.2f}")

    async def start(self):
        """启动引擎"""
        self.is_running = True
        logger.info("模拟交易引擎已启动")

    async def stop(self):
        """停止引擎"""
        self.is_running = False
        logger.info("模拟交易引擎已停止")

    def update_quote(self, code: str, quote: Dict):
        """
        更新行情

        Args:
            code: 股票代码
            quote: 行情数据 {price, bid, ask, volume, ...}
        """
        self._quotes[code] = quote
        self._update_positions(code, quote.get('price', 0))

    def _update_positions(self, code: str, price: float):
        """更新持仓"""
        if code in self.positions:
            pos = self.positions[code]
            pos['current_price'] = price
            pos['market_value'] = pos['volume'] * price
            pos['profit_loss'] = (price - pos['cost_price']) * pos['volume']
            pos['profit_pct'] = (price / pos['cost_price'] - 1) if pos['cost_price'] > 0 else 0

    async def submit_order(self, order: Order) -> str:
        """
        提交订单

        Args:
            order: 订单

        Returns:
            订单ID
        """
        # 验证订单
        if not self._validate_order(order):
            order.status = OrderStatus.REJECTED
            self.orders[order.order_id] = order
            return order.order_id

        order.status = OrderStatus.SUBMITTED
        self.orders[order.order_id] = order

        # 模拟成交
        await self._simulate_fill(order)

        return order.order_id

    def _validate_order(self, order: Order) -> bool:
        """验证订单"""
        # 检查价格
        if order.price <= 0:
            logger.warning(f"订单价格无效: {order.price}")
            return False

        # 检查数量 (必须是100的整数倍)
        if order.volume <= 0 or order.volume % 100 != 0:
            logger.warning(f"订单数量无效: {order.volume}")
            return False

        # 买入检查资金
        if order.direction == 'BUY':
            required = order.price * order.volume * 1.001  # 留余量
            if self.cash < required:
                logger.warning(f"资金不足: 需要 {required:.2f}, 可用 {self.cash:.2f}")
                return False

        # 卖出检查持仓
        elif order.direction == 'SELL':
            pos = self.positions.get(order.code)
            if not pos or pos['volume'] < order.volume:
                logger.warning(f"持仓不足: {order.code}")
                return False

        return True

    async def _simulate_fill(self, order: Order):
        """模拟成交"""
        # 模拟延迟
        await asyncio.sleep(0.1)

        quote = self._quotes.get(order.code, {})
        fill_price = quote.get('price', order.price)

        # 滑点
        if order.direction == 'BUY':
            fill_price *= 1.0005
        else:
            fill_price *= 0.9995

        # 全部成交
        order.filled_volume = order.volume
        order.avg_price = fill_price
        order.filled_amount = fill_price * order.volume

        # 计算费用
        commission = max(order.filled_amount * self.commission_rate, self.min_commission)
        stamp_duty = 0
        if order.direction == 'SELL':
            stamp_duty = order.filled_amount * self.stamp_duty_rate

        order.commission = commission + stamp_duty
        order.status = OrderStatus.FILLED
        order.update_time = datetime.now()

        # 更新资金和持仓
        self._settle_order(order)

        # 记录成交
        self.trades.append({
            'trade_id': str(uuid.uuid4())[:8],
            'order_id': order.order_id,
            'code': order.code,
            'direction': order.direction,
            'price': fill_price,
            'volume': order.volume,
            'amount': order.filled_amount,
            'commission': order.commission,
            'trade_time': datetime.now()
        })

        logger.info(f"订单成交: {order.order_id} {order.direction} {order.code} "
                   f"{order.volume}股 @ {fill_price:.2f}")

    def _settle_order(self, order: Order):
        """结算订单"""
        if order.direction == 'BUY':
            # 扣除资金
            self.cash -= (order.filled_amount + order.commission)

            # 更新持仓
            if order.code in self.positions:
                pos = self.positions[order.code]
                total_volume = pos['volume'] + order.volume
                total_cost = pos['cost_price'] * pos['volume'] + order.avg_price * order.volume
                pos['cost_price'] = total_cost / total_volume
                pos['volume'] = total_volume
            else:
                self.positions[order.code] = {
                    'code': order.code,
                    'volume': order.volume,
                    'cost_price': order.avg_price,
                    'current_price': order.avg_price,
                    'market_value': order.filled_amount,
                    'profit_loss': 0,
                    'profit_pct': 0
                }

        elif order.direction == 'SELL':
            # 增加资金
            self.cash += (order.filled_amount - order.commission)

            # 更新持仓
            pos = self.positions[order.code]
            pos['volume'] -= order.volume
            if pos['volume'] == 0:
                del self.positions[order.code]

    async def cancel_order(self, order_id: str) -> bool:
        """撤销订单"""
        order = self.orders.get(order_id)
        if not order:
            return False

        if order.status not in [OrderStatus.PENDING, OrderStatus.SUBMITTED]:
            return False

        order.status = OrderStatus.CANCELLED
        order.update_time = datetime.now()

        logger.info(f"订单已撤销: {order_id}")
        return True

    def get_position(self, code: str) -> Optional[Dict]:
        """获取持仓"""
        return self.positions.get(code)

    def get_all_positions(self) -> List[Dict]:
        """获取所有持仓"""
        return list(self.positions.values())

    def get_account_info(self) -> Dict:
        """获取账户信息"""
        market_value = sum(pos['market_value'] for pos in self.positions.values())
        total_asset = self.cash + market_value
        total_profit = total_asset - self.initial_capital

        return {
            'total_asset': total_asset,
            'market_value': market_value,
            'cash': self.cash,
            'frozen_cash': 0,
            'total_profit': total_profit,
            'profit_pct': total_profit / self.initial_capital,
            'position_count': len(self.positions)
        }

    def get_order(self, order_id: str) -> Optional[Order]:
        """获取订单"""
        return self.orders.get(order_id)

    def get_today_trades(self) -> List[Dict]:
        """获取今日成交"""
        today = date.today()
        return [t for t in self.trades if t['trade_time'].date() == today]
```

---

### 4.3 风险控制模块 (Step 12)

#### 4.3.1 风险管理器

**文件: `backend/trading/risk/manager.py`**

```python
"""
风险管理器
实现仓位控制、止盈止损、熔断机制等风控功能
"""
from typing import Dict, List, Optional, Tuple
from datetime import date, datetime, timedelta
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class RiskConfig:
    """风控配置"""
    # 仓位控制
    max_position_ratio: float = 0.8       # 最大总仓位
    single_stock_max: float = 0.1         # 单票最大仓位
    sector_max: float = 0.3               # 单行业最大仓位

    # 止盈止损
    take_profit: float = 0.15             # 止盈
    stop_loss: float = 0.08               # 止损
    trailing_stop: float = 0.05           # 移动止损

    # 熔断机制
    daily_loss_limit: float = 0.03        # 日亏损限制
    weekly_loss_limit: float = 0.08       # 周亏损限制
    consecutive_loss_stop: int = 5        # 连续亏损次数

    # 其他限制
    max_trades_per_day: int = 20          # 每日最大交易次数
    min_hold_minutes: int = 30            # 最小持仓时间

class RiskManager:
    """风险管理器"""

    def __init__(self, config: Optional[RiskConfig] = None):
        """
        初始化风险管理器

        Args:
            config: 风控配置
        """
        self.config = config or RiskConfig()

        # 状态跟踪
        self._daily_trades: int = 0
        self._daily_pnl: float = 0.0
        self._weekly_pnl: float = 0.0
        self._consecutive_losses: int = 0
        self._last_trade_date: Optional[date] = None
        self._position_highs: Dict[str, float] = {}  # 移动止损用

        # 熔断状态
        self._circuit_breaker_active: bool = False
        self._circuit_breaker_reason: str = ""

        logger.info("风险管理器初始化完成")

    def check_order(
        self,
        code: str,
        direction: str,
        volume: int,
        price: float,
        account_info: Dict,
        positions: Dict[str, Dict],
        sector: Optional[str] = None
    ) -> Tuple[bool, str]:
        """
        检查订单风险

        Args:
            code: 股票代码
            direction: 买卖方向
            volume: 数量
            price: 价格
            account_info: 账户信息
            positions: 当前持仓
            sector: 所属行业

        Returns:
            (是否通过, 原因)
        """
        # 检查熔断
        if self._circuit_breaker_active:
            return False, f"熔断中: {self._circuit_breaker_reason}"

        # 检查每日交易次数
        if self._daily_trades >= self.config.max_trades_per_day:
            return False, f"超过每日交易限制 ({self.config.max_trades_per_day}次)"

        if direction == 'BUY':
            return self._check_buy_order(code, volume, price, account_info, positions, sector)
        else:
            return self._check_sell_order(code, volume, positions)

    def _check_buy_order(
        self,
        code: str,
        volume: int,
        price: float,
        account_info: Dict,
        positions: Dict[str, Dict],
        sector: Optional[str]
    ) -> Tuple[bool, str]:
        """检查买入订单"""
        total_asset = account_info['total_asset']
        market_value = account_info['market_value']
        order_amount = volume * price

        # 检查总仓位
        new_market_value = market_value + order_amount
        if new_market_value / total_asset > self.config.max_position_ratio:
            return False, f"超过最大仓位限制 ({self.config.max_position_ratio:.0%})"

        # 检查单票仓位
        current_position = 0
        if code in positions:
            current_position = positions[code]['market_value']

        new_position = current_position + order_amount
        if new_position / total_asset > self.config.single_stock_max:
            return False, f"超过单票仓位限制 ({self.config.single_stock_max:.0%})"

        # 检查行业仓位 (如果提供了行业信息)
        if sector:
            sector_value = sum(
                pos['market_value'] for pos in positions.values()
                if pos.get('sector') == sector
            )
            new_sector_value = sector_value + order_amount
            if new_sector_value / total_asset > self.config.sector_max:
                return False, f"超过行业仓位限制 ({self.config.sector_max:.0%})"

        return True, "OK"

    def _check_sell_order(
        self,
        code: str,
        volume: int,
        positions: Dict[str, Dict]
    ) -> Tuple[bool, str]:
        """检查卖出订单"""
        pos = positions.get(code)
        if not pos:
            return False, "无持仓"

        if pos['volume'] < volume:
            return False, f"持仓不足 (持有 {pos['volume']})"

        return True, "OK"

    def check_stop_loss(self, positions: Dict[str, Dict]) -> List[Dict]:
        """
        检查止损止盈

        Args:
            positions: 当前持仓

        Returns:
            需要止损/止盈的持仓列表
        """
        signals = []

        for code, pos in positions.items():
            profit_pct = pos.get('profit_pct', 0)
            current_price = pos.get('current_price', 0)

            # 检查止盈
            if profit_pct >= self.config.take_profit:
                signals.append({
                    'code': code,
                    'action': 'SELL',
                    'reason': f'止盈 ({profit_pct:.2%})',
                    'volume': pos['volume']
                })
                continue

            # 检查止损
            if profit_pct <= -self.config.stop_loss:
                signals.append({
                    'code': code,
                    'action': 'SELL',
                    'reason': f'止损 ({profit_pct:.2%})',
                    'volume': pos['volume']
                })
                continue

            # 检查移动止损
            if code in self._position_highs:
                high = self._position_highs[code]
                if current_price > high:
                    self._position_highs[code] = current_price
                elif (high - current_price) / high >= self.config.trailing_stop:
                    signals.append({
                        'code': code,
                        'action': 'SELL',
                        'reason': f'移动止损 (从高点回落 {(high - current_price) / high:.2%})',
                        'volume': pos['volume']
                    })
            else:
                self._position_highs[code] = current_price

        return signals

    def update_daily_stats(self, pnl: float, trade_count: int = 1):
        """
        更新日内统计

        Args:
            pnl: 盈亏
            trade_count: 交易次数
        """
        today = date.today()

        # 重置日内统计
        if self._last_trade_date != today:
            self._daily_trades = 0
            self._daily_pnl = 0.0
            self._last_trade_date = today

        self._daily_trades += trade_count
        self._daily_pnl += pnl

        # 更新连续亏损
        if pnl < 0:
            self._consecutive_losses += 1
        else:
            self._consecutive_losses = 0

        # 检查熔断条件
        self._check_circuit_breaker()

    def _check_circuit_breaker(self):
        """检查熔断条件"""
        # 日亏损熔断
        if self._daily_pnl < -self.config.daily_loss_limit:
            self._trigger_circuit_breaker(f"日亏损超限 ({self._daily_pnl:.2%})")
            return

        # 连续亏损熔断
        if self._consecutive_losses >= self.config.consecutive_loss_stop:
            self._trigger_circuit_breaker(f"连续亏损 {self._consecutive_losses} 次")
            return

    def _trigger_circuit_breaker(self, reason: str):
        """触发熔断"""
        self._circuit_breaker_active = True
        self._circuit_breaker_reason = reason
        logger.warning(f"风控熔断触发: {reason}")

    def reset_circuit_breaker(self):
        """重置熔断"""
        self._circuit_breaker_active = False
        self._circuit_breaker_reason = ""
        self._consecutive_losses = 0
        logger.info("风控熔断已重置")

    def get_risk_status(self) -> Dict:
        """获取风控状态"""
        return {
            'circuit_breaker_active': self._circuit_breaker_active,
            'circuit_breaker_reason': self._circuit_breaker_reason,
            'daily_trades': self._daily_trades,
            'daily_pnl': self._daily_pnl,
            'consecutive_losses': self._consecutive_losses,
            'max_daily_trades': self.config.max_trades_per_day,
            'daily_loss_limit': self.config.daily_loss_limit
        }

    def calculate_position_size(
        self,
        code: str,
        signal_strength: float,
        account_info: Dict,
        current_positions: Dict[str, Dict]
    ) -> int:
        """
        计算建议仓位

        Args:
            code: 股票代码
            signal_strength: 信号强度 (0-1)
            account_info: 账户信息
            current_positions: 当前持仓

        Returns:
            建议买入股数 (100的整数倍)
        """
        total_asset = account_info['total_asset']
        market_value = account_info['market_value']

        # 可用仓位
        available_ratio = self.config.max_position_ratio - (market_value / total_asset)
        if available_ratio <= 0:
            return 0

        # 根据信号强度确定目标仓位
        target_ratio = min(
            self.config.single_stock_max * signal_strength,
            available_ratio
        )

        # 计算金额
        target_amount = total_asset * target_ratio

        # 获取当前价格 (假设从某处获取)
        # price = get_current_price(code)
        # volume = int(target_amount / price / 100) * 100

        # 这里返回目标金额,实际使用时需要除以价格
        return int(target_amount)
```

---

## 5. Phase 4: 可视化与前端

### 5.1 前端项目初始化 (Step 13)

#### 5.1.1 项目配置

**文件: `frontend/package.json`**

```json
{
  "name": "arcticquant-frontend",
  "version": "1.0.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview",
    "lint": "eslint . --ext ts,tsx",
    "test": "vitest"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "zustand": "^4.4.0",
    "axios": "^1.6.0",
    "lightweight-charts": "^4.1.0",
    "echarts": "^5.4.0",
    "echarts-for-react": "^3.0.2",
    "dayjs": "^1.11.0",
    "antd": "^5.12.0",
    "@ant-design/icons": "^5.2.0",
    "classnames": "^2.3.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "@vitejs/plugin-react": "^4.2.0",
    "typescript": "^5.3.0",
    "vite": "^5.0.0",
    "eslint": "^8.55.0",
    "@typescript-eslint/eslint-plugin": "^6.13.0",
    "@typescript-eslint/parser": "^6.13.0",
    "vitest": "^1.0.0"
  }
}
```

**文件: `frontend/vite.config.ts`**

```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true,
      },
    },
  },
})
```

#### 5.1.2 类型定义

**文件: `frontend/src/types/stock.ts`**

```typescript
/**
 * 股票相关类型定义
 */

export interface StockInfo {
  code: string;
  name: string;
  market: 'SH' | 'SZ' | 'BJ';
  industry?: string;
  listDate?: string;
  status: 'ACTIVE' | 'SUSPENDED' | 'DELISTED';
}

export interface KlineData {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  amount?: number;
  turnoverRate?: number;
}

export interface QuoteData {
  code: string;
  name: string;
  price: number;
  change: number;
  pctChange: number;
  open: number;
  high: number;
  low: number;
  preClose: number;
  volume: number;
  amount: number;
  bid: number;
  ask: number;
  updateTime: string;
}

export interface FactorData {
  code: string;
  tradeDate: string;
  factorName: string;
  factorValue: number;
  factorRank?: number;
}
```

**文件: `frontend/src/types/trading.ts`**

```typescript
/**
 * 交易相关类型定义
 */

export type OrderDirection = 'BUY' | 'SELL';
export type OrderStatus = 'PENDING' | 'SUBMITTED' | 'PARTIAL' | 'FILLED' | 'CANCELLED' | 'REJECTED';
export type SignalType = 'BUY' | 'SELL' | 'HOLD';

export interface Order {
  orderId: string;
  code: string;
  direction: OrderDirection;
  price: number;
  volume: number;
  filledVolume: number;
  avgPrice?: number;
  status: OrderStatus;
  commission: number;
  createTime: string;
  updateTime: string;
}

export interface Position {
  code: string;
  name?: string;
  volume: number;
  availableVolume: number;
  costPrice: number;
  currentPrice: number;
  marketValue: number;
  profitLoss: number;
  profitPct: number;
}

export interface AccountInfo {
  totalAsset: number;
  marketValue: number;
  cash: number;
  frozenCash: number;
  totalProfit: number;
  todayProfit: number;
  profitPct: number;
}

export interface AISignal {
  id: number;
  code: string;
  signalType: SignalType;
  factorScore: number;
  lstmPrediction: number;
  lstmProb: number[];
  sentimentScore: number;
  consensusScore: number;
  confidence: number;
  createTime: string;
  isExecuted: boolean;
}

export interface Trade {
  tradeId: string;
  orderId: string;
  code: string;
  direction: OrderDirection;
  price: number;
  volume: number;
  amount: number;
  commission: number;
  tradeTime: string;
}
```

#### 5.1.3 状态管理

**文件: `frontend/src/stores/tradingStore.ts`**

```typescript
/**
 * 交易状态管理
 */
import { create } from 'zustand';
import type { Position, Order, AccountInfo, AISignal } from '@/types/trading';

interface TradingState {
  // 账户信息
  account: AccountInfo | null;
  // 持仓列表
  positions: Position[];
  // 订单列表
  orders: Order[];
  // AI信号
  signals: AISignal[];
  // 加载状态
  isLoading: boolean;
  // 错误信息
  error: string | null;

  // Actions
  setAccount: (account: AccountInfo) => void;
  setPositions: (positions: Position[]) => void;
  addOrder: (order: Order) => void;
  updateOrder: (orderId: string, updates: Partial<Order>) => void;
  setSignals: (signals: AISignal[]) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
}

export const useTradingStore = create<TradingState>((set) => ({
  account: null,
  positions: [],
  orders: [],
  signals: [],
  isLoading: false,
  error: null,

  setAccount: (account) => set({ account }),

  setPositions: (positions) => set({ positions }),

  addOrder: (order) => set((state) => ({
    orders: [order, ...state.orders]
  })),

  updateOrder: (orderId, updates) => set((state) => ({
    orders: state.orders.map((o) =>
      o.orderId === orderId ? { ...o, ...updates } : o
    )
  })),

  setSignals: (signals) => set({ signals }),

  setLoading: (isLoading) => set({ isLoading }),

  setError: (error) => set({ error }),
}));
```

**文件: `frontend/src/stores/stockStore.ts`**

```typescript
/**
 * 股票数据状态管理
 */
import { create } from 'zustand';
import type { StockInfo, QuoteData, KlineData } from '@/types/stock';

interface StockState {
  // 股票列表
  stockList: StockInfo[];
  // 自选股
  watchlist: string[];
  // 实时行情
  quotes: Map<string, QuoteData>;
  // 当前选中股票
  currentStock: string | null;
  // K线数据
  klineData: KlineData[];

  // Actions
  setStockList: (stocks: StockInfo[]) => void;
  addToWatchlist: (code: string) => void;
  removeFromWatchlist: (code: string) => void;
  updateQuote: (code: string, quote: QuoteData) => void;
  setCurrentStock: (code: string | null) => void;
  setKlineData: (data: KlineData[]) => void;
}

export const useStockStore = create<StockState>((set) => ({
  stockList: [],
  watchlist: [],
  quotes: new Map(),
  currentStock: null,
  klineData: [],

  setStockList: (stockList) => set({ stockList }),

  addToWatchlist: (code) => set((state) => ({
    watchlist: state.watchlist.includes(code)
      ? state.watchlist
      : [...state.watchlist, code]
  })),

  removeFromWatchlist: (code) => set((state) => ({
    watchlist: state.watchlist.filter((c) => c !== code)
  })),

  updateQuote: (code, quote) => set((state) => {
    const newQuotes = new Map(state.quotes);
    newQuotes.set(code, quote);
    return { quotes: newQuotes };
  }),

  setCurrentStock: (currentStock) => set({ currentStock }),

  setKlineData: (klineData) => set({ klineData }),
}));
```

---

### 5.2 核心组件开发 (Step 14)

#### 5.2.1 K线图表组件

**文件: `frontend/src/components/charts/KLineChart.tsx`**

```typescript
/**
 * K线图表组件
 * 使用 Lightweight Charts 库
 */
import React, { useEffect, useRef, useState } from 'react';
import { createChart, IChartApi, ISeriesApi, CandlestickData } from 'lightweight-charts';
import type { KlineData } from '@/types/stock';

interface KLineChartProps {
  data: KlineData[];
  height?: number;
  showVolume?: boolean;
  showMA?: boolean;
}

export const KLineChart: React.FC<KLineChartProps> = ({
  data,
  height = 400,
  showVolume = true,
  showMA = true,
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const candlestickRef = useRef<ISeriesApi<'Candlestick'> | null>(null);
  const volumeRef = useRef<ISeriesApi<'Histogram'> | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    // 创建图表
    const chart = createChart(containerRef.current, {
      width: containerRef.current.clientWidth,
      height: height,
      layout: {
        background: { type: 'solid', color: '#1e1e2f' },
        textColor: '#d1d4dc',
      },
      grid: {
        vertLines: { color: '#2B2B43' },
        horzLines: { color: '#2B2B43' },
      },
      crosshair: {
        mode: 1,
      },
      rightPriceScale: {
        borderColor: '#2B2B43',
      },
      timeScale: {
        borderColor: '#2B2B43',
        timeVisible: true,
      },
    });

    chartRef.current = chart;

    // 创建K线系列
    const candlestickSeries = chart.addCandlestickSeries({
      upColor: '#ef5350',
      downColor: '#26a69a',
      borderDownColor: '#26a69a',
      borderUpColor: '#ef5350',
      wickDownColor: '#26a69a',
      wickUpColor: '#ef5350',
    });
    candlestickRef.current = candlestickSeries;

    // 创建成交量系列
    if (showVolume) {
      const volumeSeries = chart.addHistogramSeries({
        color: '#26a69a',
        priceFormat: {
          type: 'volume',
        },
        priceScaleId: '',
      });
      volumeRef.current = volumeSeries;

      // 设置成交量高度
      chart.priceScale('').applyOptions({
        scaleMargins: {
          top: 0.8,
          bottom: 0,
        },
      });
    }

    // 响应式调整
    const handleResize = () => {
      if (containerRef.current && chartRef.current) {
        chartRef.current.applyOptions({
          width: containerRef.current.clientWidth,
        });
      }
    };

    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      chart.remove();
    };
  }, [height, showVolume]);

  // 更新数据
  useEffect(() => {
    if (!candlestickRef.current || data.length === 0) return;

    // 转换K线数据
    const candleData: CandlestickData[] = data.map((item) => ({
      time: item.date as any,
      open: item.open,
      high: item.high,
      low: item.low,
      close: item.close,
    }));

    candlestickRef.current.setData(candleData);

    // 更新成交量
    if (volumeRef.current && showVolume) {
      const volumeData = data.map((item) => ({
        time: item.date as any,
        value: item.volume,
        color: item.close >= item.open ? '#ef5350' : '#26a69a',
      }));
      volumeRef.current.setData(volumeData);
    }

    // 添加均线
    if (showMA && chartRef.current) {
      // MA5
      const ma5Data = calculateMA(data, 5);
      const ma5Series = chartRef.current.addLineSeries({
        color: '#f0a000',
        lineWidth: 1,
      });
      ma5Series.setData(ma5Data);

      // MA20
      const ma20Data = calculateMA(data, 20);
      const ma20Series = chartRef.current.addLineSeries({
        color: '#00a0f0',
        lineWidth: 1,
      });
      ma20Series.setData(ma20Data);
    }

    // 自适应显示
    chartRef.current?.timeScale().fitContent();
  }, [data, showVolume, showMA]);

  return <div ref={containerRef} style={{ width: '100%' }} />;
};

// 计算均线
function calculateMA(data: KlineData[], period: number) {
  const result = [];
  for (let i = 0; i < data.length; i++) {
    if (i < period - 1) continue;
    let sum = 0;
    for (let j = 0; j < period; j++) {
      sum += data[i - j].close;
    }
    result.push({
      time: data[i].date as any,
      value: sum / period,
    });
  }
  return result;
}

export default KLineChart;
```

#### 5.2.2 持仓列表组件

**文件: `frontend/src/components/trading/PositionList.tsx`**

```typescript
/**
 * 持仓列表组件
 */
import React from 'react';
import { Table, Tag, Button, Space, Typography } from 'antd';
import type { ColumnsType } from 'antd/es/table';
import type { Position } from '@/types/trading';

const { Text } = Typography;

interface PositionListProps {
  positions: Position[];
  onSell?: (code: string, volume: number) => void;
  loading?: boolean;
}

export const PositionList: React.FC<PositionListProps> = ({
  positions,
  onSell,
  loading = false,
}) => {
  const columns: ColumnsType<Position> = [
    {
      title: '股票代码',
      dataIndex: 'code',
      key: 'code',
      width: 100,
    },
    {
      title: '股票名称',
      dataIndex: 'name',
      key: 'name',
      width: 100,
    },
    {
      title: '持仓数量',
      dataIndex: 'volume',
      key: 'volume',
      width: 100,
      align: 'right',
      render: (vol: number) => vol.toLocaleString(),
    },
    {
      title: '可用数量',
      dataIndex: 'availableVolume',
      key: 'availableVolume',
      width: 100,
      align: 'right',
      render: (vol: number) => vol.toLocaleString(),
    },
    {
      title: '成本价',
      dataIndex: 'costPrice',
      key: 'costPrice',
      width: 100,
      align: 'right',
      render: (price: number) => price.toFixed(2),
    },
    {
      title: '现价',
      dataIndex: 'currentPrice',
      key: 'currentPrice',
      width: 100,
      align: 'right',
      render: (price: number) => price.toFixed(2),
    },
    {
      title: '市值',
      dataIndex: 'marketValue',
      key: 'marketValue',
      width: 120,
      align: 'right',
      render: (val: number) => `¥${val.toLocaleString()}`,
    },
    {
      title: '盈亏',
      dataIndex: 'profitLoss',
      key: 'profitLoss',
      width: 120,
      align: 'right',
      render: (pnl: number) => (
        <Text type={pnl >= 0 ? 'danger' : 'success'}>
          {pnl >= 0 ? '+' : ''}{pnl.toLocaleString()}
        </Text>
      ),
    },
    {
      title: '盈亏比例',
      dataIndex: 'profitPct',
      key: 'profitPct',
      width: 100,
      align: 'right',
      render: (pct: number) => (
        <Tag color={pct >= 0 ? 'red' : 'green'}>
          {pct >= 0 ? '+' : ''}{(pct * 100).toFixed(2)}%
        </Tag>
      ),
    },
    {
      title: '操作',
      key: 'action',
      width: 100,
      render: (_, record) => (
        <Space>
          <Button
            type="primary"
            danger
            size="small"
            disabled={record.availableVolume === 0}
            onClick={() => onSell?.(record.code, record.availableVolume)}
          >
            卖出
          </Button>
        </Space>
      ),
    },
  ];

  return (
    <Table
      columns={columns}
      dataSource={positions}
      rowKey="code"
      loading={loading}
      size="small"
      pagination={false}
      scroll={{ x: 1100 }}
      summary={(pageData) => {
        const totalMarketValue = pageData.reduce((sum, p) => sum + p.marketValue, 0);
        const totalProfitLoss = pageData.reduce((sum, p) => sum + p.profitLoss, 0);

        return (
          <Table.Summary.Row>
            <Table.Summary.Cell index={0} colSpan={6}>
              <Text strong>合计</Text>
            </Table.Summary.Cell>
            <Table.Summary.Cell index={6} align="right">
              <Text strong>¥{totalMarketValue.toLocaleString()}</Text>
            </Table.Summary.Cell>
            <Table.Summary.Cell index={7} align="right">
              <Text strong type={totalProfitLoss >= 0 ? 'danger' : 'success'}>
                {totalProfitLoss >= 0 ? '+' : ''}{totalProfitLoss.toLocaleString()}
              </Text>
            </Table.Summary.Cell>
            <Table.Summary.Cell index={8} colSpan={2} />
          </Table.Summary.Row>
        );
      }}
    />
  );
};

export default PositionList;
```

#### 5.2.3 AI信号卡片组件

**文件: `frontend/src/components/trading/SignalCard.tsx`**

```typescript
/**
 * AI信号卡片组件
 */
import React from 'react';
import { Card, Progress, Tag, Space, Typography, Tooltip } from 'antd';
import {
  ArrowUpOutlined,
  ArrowDownOutlined,
  MinusOutlined,
  RobotOutlined,
} from '@ant-design/icons';
import type { AISignal } from '@/types/trading';

const { Text, Title } = Typography;

interface SignalCardProps {
  signal: AISignal;
  stockName?: string;
  onExecute?: (signal: AISignal) => void;
}

export const SignalCard: React.FC<SignalCardProps> = ({
  signal,
  stockName,
  onExecute,
}) => {
  const getSignalIcon = () => {
    switch (signal.signalType) {
      case 'BUY':
        return <ArrowUpOutlined style={{ color: '#cf1322' }} />;
      case 'SELL':
        return <ArrowDownOutlined style={{ color: '#389e0d' }} />;
      default:
        return <MinusOutlined style={{ color: '#666' }} />;
    }
  };

  const getSignalColor = () => {
    switch (signal.signalType) {
      case 'BUY':
        return '#cf1322';
      case 'SELL':
        return '#389e0d';
      default:
        return '#666';
    }
  };

  const getSignalText = () => {
    switch (signal.signalType) {
      case 'BUY':
        return '买入';
      case 'SELL':
        return '卖出';
      default:
        return '持有';
    }
  };

  const trendLabels = ['下跌', '震荡', '上涨'];

  return (
    <Card
      size="small"
      title={
        <Space>
          <RobotOutlined />
          <Text strong>{signal.code}</Text>
          {stockName && <Text type="secondary">{stockName}</Text>}
        </Space>
      }
      extra={
        <Tag color={getSignalColor()} icon={getSignalIcon()}>
          {getSignalText()}
        </Tag>
      }
      style={{ marginBottom: 12 }}
    >
      <Space direction="vertical" style={{ width: '100%' }}>
        {/* 综合评分 */}
        <div>
          <Text type="secondary">综合评分</Text>
          <Progress
            percent={signal.consensusScore * 100}
            strokeColor={getSignalColor()}
            size="small"
            format={(pct) => `${pct?.toFixed(0)}分`}
          />
        </div>

        {/* 各模型评分 */}
        <Space split={<span style={{ color: '#ddd' }}>|</span>}>
          <Tooltip title="XGBoost多因子评分">
            <Text>
              因子: <Text strong>{(signal.factorScore * 100).toFixed(0)}</Text>
            </Text>
          </Tooltip>
          <Tooltip title={`LSTM预测: ${trendLabels[signal.lstmPrediction]}`}>
            <Text>
              趋势: <Text strong>{trendLabels[signal.lstmPrediction]}</Text>
            </Text>
          </Tooltip>
          <Tooltip title="新闻情绪分数 (-1到1)">
            <Text>
              情绪: <Text strong type={signal.sentimentScore > 0 ? 'danger' : 'success'}>
                {signal.sentimentScore > 0 ? '+' : ''}{signal.sentimentScore.toFixed(2)}
              </Text>
            </Text>
          </Tooltip>
        </Space>

        {/* 置信度 */}
        <div>
          <Text type="secondary">置信度: </Text>
          <Text strong>{(signal.confidence * 100).toFixed(0)}%</Text>
        </div>

        {/* 时间 */}
        <Text type="secondary" style={{ fontSize: 12 }}>
          {signal.createTime}
        </Text>
      </Space>
    </Card>
  );
};

export default SignalCard;
```

---

### 5.3 页面开发 (Step 15)

#### 5.3.1 仪表盘页面

**文件: `frontend/src/pages/Dashboard.tsx`**

```typescript
/**
 * 仪表盘页面
 */
import React, { useEffect, useState } from 'react';
import { Row, Col, Card, Statistic, Progress, Table, Typography } from 'antd';
import {
  ArrowUpOutlined,
  ArrowDownOutlined,
  WalletOutlined,
  LineChartOutlined,
  RobotOutlined,
} from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';
import { useTradingStore } from '@/stores/tradingStore';
import { PositionList } from '@/components/trading/PositionList';
import { SignalCard } from '@/components/trading/SignalCard';
import { tradingService } from '@/services/tradingService';

const { Title, Text } = Typography;

const Dashboard: React.FC = () => {
  const { account, positions, signals, setAccount, setPositions, setSignals } = useTradingStore();
  const [navHistory, setNavHistory] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [accountData, positionsData, signalsData, navData] = await Promise.all([
        tradingService.getAccount(),
        tradingService.getPositions(),
        tradingService.getSignals(),
        tradingService.getNavHistory(),
      ]);

      setAccount(accountData);
      setPositions(positionsData);
      setSignals(signalsData);
      setNavHistory(navData);
    } catch (error) {
      console.error('加载数据失败:', error);
    } finally {
      setLoading(false);
    }
  };

  // 净值曲线配置
  const navChartOption = {
    tooltip: {
      trigger: 'axis',
    },
    xAxis: {
      type: 'category',
      data: navHistory.map((item) => item.date),
      axisLabel: { color: '#999' },
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#999' },
    },
    series: [
      {
        name: '净值',
        type: 'line',
        data: navHistory.map((item) => item.nav),
        smooth: true,
        lineStyle: { color: '#1890ff' },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(24,144,255,0.3)' },
              { offset: 1, color: 'rgba(24,144,255,0.05)' },
            ],
          },
        },
      },
    ],
    grid: {
      left: '3%',
      right: '3%',
      bottom: '3%',
      top: '10%',
      containLabel: true,
    },
  };

  return (
    <div style={{ padding: 24 }}>
      <Title level={4}>ArcticQuant 仪表盘</Title>

      {/* 账户概览 */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="总资产"
              value={account?.totalAsset || 0}
              precision={2}
              prefix={<WalletOutlined />}
              suffix="元"
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="持仓市值"
              value={account?.marketValue || 0}
              precision={2}
              prefix={<LineChartOutlined />}
              suffix="元"
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="今日盈亏"
              value={account?.todayProfit || 0}
              precision={2}
              valueStyle={{
                color: (account?.todayProfit || 0) >= 0 ? '#cf1322' : '#3f8600',
              }}
              prefix={
                (account?.todayProfit || 0) >= 0 ? (
                  <ArrowUpOutlined />
                ) : (
                  <ArrowDownOutlined />
                )
              }
              suffix="元"
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="总收益率"
              value={(account?.profitPct || 0) * 100}
              precision={2}
              valueStyle={{
                color: (account?.profitPct || 0) >= 0 ? '#cf1322' : '#3f8600',
              }}
              prefix={
                (account?.profitPct || 0) >= 0 ? (
                  <ArrowUpOutlined />
                ) : (
                  <ArrowDownOutlined />
                )
              }
              suffix="%"
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={16}>
        {/* 净值曲线 */}
        <Col span={16}>
          <Card title="净值曲线" style={{ marginBottom: 16 }}>
            <ReactECharts option={navChartOption} style={{ height: 300 }} />
          </Card>

          {/* 持仓列表 */}
          <Card title="当前持仓">
            <PositionList positions={positions} loading={loading} />
          </Card>
        </Col>

        {/* AI信号 */}
        <Col span={8}>
          <Card
            title={
              <>
                <RobotOutlined /> AI信号
              </>
            }
            style={{ marginBottom: 16 }}
          >
            {signals.slice(0, 5).map((signal) => (
              <SignalCard key={signal.id} signal={signal} />
            ))}
            {signals.length === 0 && (
              <Text type="secondary">暂无信号</Text>
            )}
          </Card>

          {/* 仓位分布 */}
          <Card title="仓位分布">
            <Progress
              percent={((account?.marketValue || 0) / (account?.totalAsset || 1)) * 100}
              strokeColor="#1890ff"
              trailColor="#f0f0f0"
              format={(pct) => `${pct?.toFixed(1)}%`}
            />
            <div style={{ marginTop: 8 }}>
              <Text type="secondary">
                持仓 {positions.length} 只股票，剩余现金{' '}
                {(account?.cash || 0).toLocaleString()} 元
              </Text>
            </div>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard;
```

---

## 6. Phase 4: API完善与测试

### 6.1 API测试文件 (Step 16)

**文件: `tests/test.rest`**

REST Client 测试文件，用于测试所有API端点：

```http
### ArcticQuant API 测试文件
### 使用 VS Code REST Client 扩展运行

@baseUrl = http://localhost:8000
@contentType = application/json

### ==================== 健康检查 ====================

### 健康检查
GET {{baseUrl}}/health

### 就绪检查
GET {{baseUrl}}/api/v1/health/ready

### ==================== 股票数据 ====================

### 获取股票列表
GET {{baseUrl}}/api/v1/stocks?limit=20&market=SH

### 获取单只股票信息
GET {{baseUrl}}/api/v1/stocks/600519.SH

### 获取股票K线数据
GET {{baseUrl}}/api/v1/stocks/600519.SH/kline?start_date=2024-01-01&end_date=2024-12-31&limit=100

### 获取股票因子数据
GET {{baseUrl}}/api/v1/stocks/600519.SH/factors?trade_date=2024-12-01

### ==================== AI信号 ====================

### 获取AI信号列表
GET {{baseUrl}}/api/v1/ai/signals?limit=50

### 获取指定股票的信号
GET {{baseUrl}}/api/v1/ai/signals?code=600519.SH

### 触发AI分析
POST {{baseUrl}}/api/v1/ai/analyze
Content-Type: {{contentType}}

{
    "codes": ["600519.SH", "000858.SZ"],
    "include_sentiment": true
}

### ==================== 交易管理 ====================

### 获取账户信息
GET {{baseUrl}}/api/v1/trading/account

### 获取持仓列表
GET {{baseUrl}}/api/v1/trading/positions

### 获取订单列表
GET {{baseUrl}}/api/v1/trading/orders?status=PENDING

### 创建买入订单
POST {{baseUrl}}/api/v1/trading/orders
Content-Type: {{contentType}}

{
    "code": "600519.SH",
    "direction": "BUY",
    "price": 1800.00,
    "volume": 100,
    "order_type": "LIMIT"
}

### 创建卖出订单
POST {{baseUrl}}/api/v1/trading/orders
Content-Type: {{contentType}}

{
    "code": "600519.SH",
    "direction": "SELL",
    "price": 1850.00,
    "volume": 100,
    "order_type": "LIMIT"
}

### 取消订单
DELETE {{baseUrl}}/api/v1/trading/orders/{{orderId}}

### ==================== 回测系统 ====================

### 运行回测
POST {{baseUrl}}/api/v1/backtest/run
Content-Type: {{contentType}}

{
    "strategy": "factor_momentum",
    "start_date": "2024-01-01",
    "end_date": "2024-12-31",
    "initial_capital": 1000000,
    "commission": 0.0003,
    "slippage": 0.001,
    "params": {
        "top_n": 10,
        "rebalance_days": 20
    }
}

### 获取回测结果
GET {{baseUrl}}/api/v1/backtest/results/{{backtestId}}

### 获取回测历史
GET {{baseUrl}}/api/v1/backtest/history?limit=10

### ==================== WebSocket ====================

### WebSocket 连接 (实时行情)
# WEBSOCKET {{baseUrl}}/ws/quotes

### WebSocket 连接 (交易信号)
# WEBSOCKET {{baseUrl}}/ws/signals
```

---

## 7. Phase 5: 数据初始化

### 7.1 种子数据 (Step 17)

**文件: `scripts/seed.sql`**

包含A股示例数据的种子文件：

```sql
-- ArcticQuant 种子数据
-- 执行: psql -U arctic -d arcticquant -f seed.sql

-- ==================== 股票基本信息 ====================
INSERT INTO stock_info (code, name, market, industry, sector, list_date, status, is_hs300, is_zz500) VALUES
-- 白酒行业
('600519.SH', '贵州茅台', 'SH', '白酒', '食品饮料', '2001-08-27', 'ACTIVE', true, false),
('000858.SZ', '五粮液', 'SZ', '白酒', '食品饮料', '1998-04-27', 'ACTIVE', true, false),
('000568.SZ', '泸州老窖', 'SZ', '白酒', '食品饮料', '1994-05-09', 'ACTIVE', true, false),
('002304.SZ', '洋河股份', 'SZ', '白酒', '食品饮料', '2009-11-06', 'ACTIVE', true, false),
('603369.SH', '今世缘', 'SH', '白酒', '食品饮料', '2014-07-03', 'ACTIVE', false, true),
-- 新能源
('300750.SZ', '宁德时代', 'SZ', '电池', '新能源', '2018-06-11', 'ACTIVE', true, false),
('002594.SZ', '比亚迪', 'SZ', '汽车', '新能源', '2011-06-30', 'ACTIVE', true, false),
('601012.SH', '隆基绿能', 'SH', '光伏', '新能源', '2012-04-11', 'ACTIVE', true, false),
('600438.SH', '通威股份', 'SH', '光伏', '新能源', '2004-03-02', 'ACTIVE', true, false),
('002129.SZ', '中环股份', 'SZ', '半导体', '新能源', '2007-04-20', 'ACTIVE', false, true),
-- 金融
('601318.SH', '中国平安', 'SH', '保险', '金融', '2007-03-01', 'ACTIVE', true, false),
('600036.SH', '招商银行', 'SH', '银行', '金融', '2002-04-09', 'ACTIVE', true, false),
('601166.SH', '兴业银行', 'SH', '银行', '金融', '2007-02-05', 'ACTIVE', true, false),
('600030.SH', '中信证券', 'SH', '证券', '金融', '2003-01-06', 'ACTIVE', true, false),
('601688.SH', '华泰证券', 'SH', '证券', '金融', '2010-02-26', 'ACTIVE', true, false),
-- 科技
('002475.SZ', '立讯精密', 'SZ', '电子元件', '科技', '2010-09-15', 'ACTIVE', true, false),
('000725.SZ', '京东方A', 'SZ', '显示面板', '科技', '1997-06-10', 'ACTIVE', true, false),
('002415.SZ', '海康威视', 'SZ', '安防', '科技', '2010-05-28', 'ACTIVE', true, false),
('300059.SZ', '东方财富', 'SZ', '互联网', '科技', '2010-03-19', 'ACTIVE', true, false),
('688981.SH', '中芯国际', 'SH', '半导体', '科技', '2020-07-16', 'ACTIVE', true, false),
-- 医药
('600276.SH', '恒瑞医药', 'SH', '制药', '医药', '2000-10-18', 'ACTIVE', true, false),
('000538.SZ', '云南白药', 'SZ', '中药', '医药', '1993-12-15', 'ACTIVE', true, false),
('300760.SZ', '迈瑞医疗', 'SZ', '医疗器械', '医药', '2018-10-16', 'ACTIVE', true, false),
('002007.SZ', '华兰生物', 'SZ', '生物制品', '医药', '2004-06-25', 'ACTIVE', false, true),
('300015.SZ', '爱尔眼科', 'SZ', '医疗服务', '医药', '2009-10-30', 'ACTIVE', true, false),
-- 消费
('000651.SZ', '格力电器', 'SZ', '家电', '消费', '1996-11-18', 'ACTIVE', true, false),
('000333.SZ', '美的集团', 'SZ', '家电', '消费', '2013-09-18', 'ACTIVE', true, false),
('600887.SH', '伊利股份', 'SH', '乳业', '消费', '1996-03-12', 'ACTIVE', true, false),
('603288.SH', '海天味业', 'SH', '调味品', '消费', '2014-02-11', 'ACTIVE', true, false),
('002714.SZ', '牧原股份', 'SZ', '畜禽养殖', '消费', '2014-01-28', 'ACTIVE', true, false),
-- 基建/地产
('601668.SH', '中国建筑', 'SH', '建筑', '基建', '2009-07-29', 'ACTIVE', true, false),
('601390.SH', '中国中铁', 'SH', '铁路', '基建', '2007-12-03', 'ACTIVE', true, false),
('000002.SZ', '万科A', 'SZ', '房地产', '地产', '1991-01-29', 'ACTIVE', true, false),
('600048.SH', '保利发展', 'SH', '房地产', '地产', '2006-07-31', 'ACTIVE', true, false),
('001979.SZ', '招商蛇口', 'SZ', '房地产', '地产', '2015-12-30', 'ACTIVE', true, false),
-- 通信
('600050.SH', '中国联通', 'SH', '电信', '通信', '2002-10-09', 'ACTIVE', true, false),
('601728.SH', '中国电信', 'SH', '电信', '通信', '2021-08-20', 'ACTIVE', true, false),
('000063.SZ', '中兴通讯', 'SZ', '通信设备', '通信', '1997-11-18', 'ACTIVE', true, false),
('002371.SZ', '北方华创', 'SZ', '半导体设备', '通信', '2010-03-26', 'ACTIVE', false, true),
('688008.SH', '澜起科技', 'SH', '芯片', '通信', '2019-07-22', 'ACTIVE', true, false),
-- 能源/资源
('601857.SH', '中国石油', 'SH', '石油', '能源', '2007-11-05', 'ACTIVE', true, false),
('600028.SH', '中国石化', 'SH', '石油', '能源', '2001-08-08', 'ACTIVE', true, false),
('601088.SH', '中国神华', 'SH', '煤炭', '能源', '2007-10-09', 'ACTIVE', true, false),
('600585.SH', '海螺水泥', 'SH', '水泥', '建材', '2002-02-07', 'ACTIVE', true, false),
('002466.SZ', '天齐锂业', 'SZ', '锂矿', '新能源', '2010-08-31', 'ACTIVE', true, false),
-- 交通运输
('601006.SH', '大秦铁路', 'SH', '铁路运输', '交通', '2006-08-01', 'ACTIVE', true, false),
('600029.SH', '南方航空', 'SH', '航空', '交通', '2003-07-25', 'ACTIVE', true, false),
('601111.SH', '中国国航', 'SH', '航空', '交通', '2006-08-18', 'ACTIVE', true, false),
('601919.SH', '中远海控', 'SH', '航运', '交通', '2007-06-26', 'ACTIVE', true, false),
('002352.SZ', '顺丰控股', 'SZ', '快递', '交通', '2017-02-24', 'ACTIVE', true, false)
ON CONFLICT (code) DO UPDATE SET
    name = EXCLUDED.name,
    industry = EXCLUDED.industry,
    is_hs300 = EXCLUDED.is_hs300;

-- ==================== 交易日历 (2024-2025) ====================
INSERT INTO trade_calendar (cal_date, is_open, exchange) VALUES
('2024-01-02', true, 'SSE'),
('2024-01-03', true, 'SSE'),
('2024-01-04', true, 'SSE'),
('2024-01-05', true, 'SSE'),
('2024-01-06', false, 'SSE'),
('2024-01-07', false, 'SSE'),
('2024-01-08', true, 'SSE'),
('2025-01-02', true, 'SSE'),
('2025-01-03', true, 'SSE'),
('2025-01-06', true, 'SSE'),
('2025-01-07', true, 'SSE'),
('2025-01-08', true, 'SSE')
ON CONFLICT (cal_date) DO NOTHING;

-- ==================== 初始账户资金 ====================
INSERT INTO account (id, total_asset, market_value, available_cash, frozen_cash, total_profit, today_profit)
VALUES (1, 1000000.00, 0.00, 1000000.00, 0.00, 0.00, 0.00)
ON CONFLICT (id) DO UPDATE SET
    total_asset = 1000000.00,
    available_cash = 1000000.00;

-- ==================== 提交 ====================
COMMIT;
```

---

## 8. Phase 6: 前端核心功能

### 8.1 前端项目结构 (Step 18)

参见原 Phase 4 中的前端开发内容。

主要包含：
- React 18 + TypeScript + Vite 项目初始化
- K线图表组件 (Lightweight Charts)
- Dashboard 仪表盘
- 持仓管理页面
- AI信号展示页面
- WebSocket 实时推送集成

---

## 9. Phase 7: 扩展功能实现

### 9.1 UI/UX 优化 (Step 19)

参考 Apple 官网设计风格，优化整体 UI/UX：

**设计原则：**

1. **简约主义** - 去除冗余元素，突出核心信息
2. **留白艺术** - 充分利用负空间，增强视觉层次
3. **微交互** - 精致的动画过渡效果
4. **一致性** - 统一的设计语言和组件风格

**优化要点：**

```css
/* Apple 风格设计变量 */
:root {
  /* 颜色系统 */
  --color-bg-primary: #ffffff;
  --color-bg-secondary: #f5f5f7;
  --color-text-primary: #1d1d1f;
  --color-text-secondary: #86868b;
  --color-accent: #0071e3;
  --color-success: #34c759;
  --color-danger: #ff3b30;
  
  /* 字体 */
  --font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', sans-serif;
  --font-size-hero: 56px;
  --font-size-title: 32px;
  --font-size-body: 17px;
  --font-weight-bold: 600;
  
  /* 圆角 */
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 18px;
  
  /* 阴影 */
  --shadow-sm: 0 2px 8px rgba(0, 0, 0, 0.04);
  --shadow-md: 0 4px 16px rgba(0, 0, 0, 0.08);
  --shadow-lg: 0 8px 32px rgba(0, 0, 0, 0.12);
  
  /* 过渡 */
  --transition-fast: 0.2s ease;
  --transition-normal: 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
```

**交互增强：**

```typescript
// 平滑滚动效果
const smoothScroll = {
  behavior: 'smooth',
  block: 'start',
};

// 卡片悬浮效果
const cardHoverVariants = {
  rest: { scale: 1, boxShadow: 'var(--shadow-sm)' },
  hover: { 
    scale: 1.02, 
    boxShadow: 'var(--shadow-lg)',
    transition: { duration: 0.3 }
  },
};

// 数据加载骨架屏
const SkeletonLoader = () => (
  <div className="animate-pulse bg-gray-100 rounded-lg h-full" />
);
```

---

## 10. Phase 8: 测试与优化

### 10.1 单元测试 (Step 20)

**后端测试覆盖：**

```bash
# 运行所有测试
pytest tests/ -v --cov=backend --cov-report=html

# 运行指定模块测试
pytest tests/backend/test_ai/ -v
pytest tests/backend/test_trading/ -v

# 生成覆盖率报告
pytest --cov=backend --cov-report=term-missing
```

**前端测试：**

```bash
# 单元测试
npm run test

# 组件测试
npm run test:components

# E2E 测试
npm run test:e2e
```

### 10.2 性能优化 (Step 21)

**后端优化：**
- 数据库查询优化 (索引、批量操作)
- Redis 缓存策略
- 异步任务处理

**前端优化：**
- 代码分割 (Code Splitting)
- 懒加载 (Lazy Loading)
- 虚拟列表 (大数据量渲染)

---

## 11. Phase 9: 部署与交付

### 6.1 Docker部署配置 (Step 16)

#### 6.1.1 前端Dockerfile

**文件: `docker/Dockerfile.frontend`**

```dockerfile
# 构建阶段
FROM node:18-alpine as builder

WORKDIR /app

# 复制依赖文件
COPY frontend/package*.json ./

# 安装依赖
RUN npm ci

# 复制源代码
COPY frontend/ ./

# 构建
RUN npm run build

# 生产阶段
FROM nginx:alpine

# 复制构建产物
COPY --from=builder /app/dist /usr/share/nginx/html

# 复制nginx配置
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

**文件: `docker/nginx.conf`**

```nginx
server {
    listen 80;
    server_name localhost;

    root /usr/share/nginx/html;
    index index.html;

    # 前端路由支持
    location / {
        try_files $uri $uri/ /index.html;
    }

    # API代理
    location /api {
        proxy_pass http://backend:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_cache_bypass $http_upgrade;
    }

    # WebSocket代理
    location /ws {
        proxy_pass http://backend:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "Upgrade";
        proxy_set_header Host $host;
    }

    # 静态资源缓存
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # gzip压缩
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
}
```

---

### 6.2 监控与日志 (Step 17)

#### 6.2.1 日志配置

**文件: `configs/logging.yaml`**

```yaml
version: 1
disable_existing_loggers: false

formatters:
  standard:
    format: '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    datefmt: '%Y-%m-%d %H:%M:%S'
  json:
    class: pythonjsonlogger.jsonlogger.JsonFormatter
    format: '%(asctime)s %(name)s %(levelname)s %(message)s'

handlers:
  console:
    class: logging.StreamHandler
    level: INFO
    formatter: standard
    stream: ext://sys.stdout

  file:
    class: logging.handlers.RotatingFileHandler
    level: INFO
    formatter: standard
    filename: logs/arcticquant.log
    maxBytes: 10485760  # 10MB
    backupCount: 10
    encoding: utf8

  error_file:
    class: logging.handlers.RotatingFileHandler
    level: ERROR
    formatter: standard
    filename: logs/error.log
    maxBytes: 10485760
    backupCount: 10
    encoding: utf8

  trading_file:
    class: logging.handlers.RotatingFileHandler
    level: INFO
    formatter: json
    filename: logs/trading.log
    maxBytes: 10485760
    backupCount: 30
    encoding: utf8

loggers:
  arcticquant:
    level: INFO
    handlers: [console, file, error_file]
    propagate: false

  arcticquant.trading:
    level: INFO
    handlers: [console, trading_file]
    propagate: false

  arcticquant.ai:
    level: INFO
    handlers: [console, file]
    propagate: false

root:
  level: INFO
  handlers: [console, file]
```

---

## 12. 依赖关系图

```
┌─────────────────────────────────────────────────────────────────┐
│                    ArcticQuant 依赖关系                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Phase 1 (基础设施)                                             │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐        │
│  │ 环境配置    │ →  │ 数据库设计  │ →  │ 数据采集    │        │
│  └─────────────┘    └─────────────┘    └──────┬──────┘        │
│                                                │                │
│  Phase 2 (AI模型)                              ▼                │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐        │
│  │ 因子计算    │ →  │ XGBoost     │    │ LSTM        │        │
│  └─────────────┘    └──────┬──────┘    └──────┬──────┘        │
│                            │                   │                │
│                            └─────────┬─────────┘                │
│                                      ▼                          │
│  ┌─────────────┐    ┌─────────────────────────┐                │
│  │ 情绪分析    │ →  │    AI Agent 集群        │                │
│  └─────────────┘    └───────────┬─────────────┘                │
│                                 │                               │
│  Phase 3 (交易系统)             ▼                               │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐        │
│  │ 回测引擎    │    │ 模拟交易    │    │ 风险控制    │        │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘        │
│         │                  │                   │                │
│         └──────────────────┼───────────────────┘                │
│                            ▼                                    │
│  Phase 4 (前端)    ┌─────────────────────────┐                 │
│                    │    交易执行引擎          │                 │
│  ┌─────────────┐  └───────────┬─────────────┘                 │
│  │ React前端   │              │                                │
│  │ - 仪表盘    │◄─────────────┤                                │
│  │ - K线图表   │              │                                │
│  │ - 持仓管理  │              ▼                                │
│  └─────────────┘  ┌─────────────────────────┐                 │
│                   │    WebSocket实时推送     │                 │
│  Phase 5 (运维)   └─────────────────────────┘                 │
│  ┌─────────────┐    ┌─────────────┐                           │
│  │ Docker部署  │    │ 监控告警    │                           │
│  └─────────────┘    └─────────────┘                           │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 13. 测试策略

### 13.1 测试覆盖要求

| 模块 | 测试类型 | 覆盖率要求 |
|------|---------|-----------|
| 数据采集 | 单元测试 + 集成测试 | >80% |
| 因子计算 | 单元测试 | >90% |
| AI模型 | 单元测试 + 模型验证 | >85% |
| 回测引擎 | 单元测试 + 端到端测试 | >85% |
| 交易引擎 | 单元测试 + 集成测试 | >90% |
| API接口 | 接口测试 | >95% |
| 前端组件 | 组件测试 | >70% |

### 13.2 测试示例

**文件: `tests/backend/test_ai/test_xgboost.py`**

```python
"""
XGBoost模型测试
"""
import pytest
import pandas as pd
import numpy as np
from datetime import date, timedelta

from backend.ai.xgboost.model import XGBoostFactorModel
from backend.ai.xgboost.trainer import XGBoostTrainer

@pytest.fixture
def sample_factor_data():
    """生成测试因子数据"""
    np.random.seed(42)
    dates = pd.date_range(start='2024-01-01', periods=100, freq='D')
    codes = ['600519.SH', '000858.SZ', '002475.SZ']

    data = []
    for code in codes:
        for d in dates:
            data.append({
                'code': code,
                'trade_date': d.date(),
                'PE_TTM': np.random.uniform(10, 50),
                'PB_LF': np.random.uniform(1, 10),
                'ROE': np.random.uniform(0.05, 0.3),
                'MOM_1M': np.random.uniform(-0.1, 0.1),
                'RSI_14': np.random.uniform(30, 70),
            })
    return pd.DataFrame(data)

@pytest.fixture
def sample_kline_data():
    """生成测试K线数据"""
    np.random.seed(42)
    dates = pd.date_range(start='2024-01-01', periods=110, freq='D')
    codes = ['600519.SH', '000858.SZ', '002475.SZ']

    data = []
    for code in codes:
        price = 100
        for d in dates:
            change = np.random.uniform(-0.03, 0.03)
            price *= (1 + change)
            data.append({
                'code': code,
                'trade_date': d.date(),
                'close': price,
            })
    return pd.DataFrame(data)

class TestXGBoostFactorModel:
    """XGBoost模型测试"""

    def test_model_init(self):
        """测试模型初始化"""
        model = XGBoostFactorModel()
        assert model.config is not None
        assert model._is_trained == False

    def test_prepare_features(self, sample_factor_data, sample_kline_data):
        """测试特征准备"""
        model = XGBoostFactorModel()
        X, y = model.prepare_features(sample_factor_data, sample_kline_data)

        assert len(X) > 0
        assert len(X) == len(y)
        assert 'PE_TTM' in X.columns

    def test_train(self, sample_factor_data, sample_kline_data):
        """测试模型训练"""
        model = XGBoostFactorModel()
        X, y = model.prepare_features(sample_factor_data, sample_kline_data)

        # 划分数据
        split_idx = int(len(X) * 0.8)
        X_train, X_val = X.iloc[:split_idx], X.iloc[split_idx:]
        y_train, y_val = y.iloc[:split_idx], y.iloc[split_idx:]

        result = model.train(X_train, y_train, X_val, y_val)

        assert model._is_trained == True
        assert 'n_samples' in result
        assert model.feature_importance is not None

    def test_predict(self, sample_factor_data, sample_kline_data):
        """测试预测"""
        model = XGBoostFactorModel()
        X, y = model.prepare_features(sample_factor_data, sample_kline_data)
        model.train(X, y)

        predictions = model.predict(X)

        assert len(predictions) == len(X)
        assert all(0 <= p <= 1 for p in predictions)

    def test_save_load(self, sample_factor_data, sample_kline_data, tmp_path):
        """测试模型保存和加载"""
        model = XGBoostFactorModel()
        X, y = model.prepare_features(sample_factor_data, sample_kline_data)
        model.train(X, y)

        # 保存
        save_path = tmp_path / "model.pkl"
        model.save(str(save_path))

        # 加载
        new_model = XGBoostFactorModel()
        new_model.load(str(save_path))

        assert new_model._is_trained == True
        assert new_model.feature_names == model.feature_names
```

---

## 14. 风险缓解措施

### 14.1 技术风险

| 风险 | 缓解措施 |
|------|---------|
| 模型过拟合 | 严格的交叉验证、Walk-forward测试、定期模型更新 |
| 数据质量问题 | 数据清洗流程、异常值检测、多数据源交叉验证 |
| 系统性能瓶颈 | 缓存策略、数据库优化、异步处理 |
| 交易接口故障 | 重试机制、备用接口、手动干预入口 |

### 14.2 运营风险

| 风险 | 缓解措施 |
|------|---------|
| 策略失效 | 多策略组合、持续监控、定期回测验证 |
| 极端行情 | 熔断机制、仓位上限、止损纪律 |
| 监管合规 | 遵守相关法规、个人使用为主、保留操作日志 |

---

## 15. 开发工具配置

### 15.1 Pre-commit 配置

**文件: `.pre-commit-config.yaml`**

```yaml
repos:
  # Python 代码格式化
  - repo: https://github.com/psf/black
    rev: 23.12.1
    hooks:
      - id: black
        language_version: python3.10
        args: [--line-length=100]

  # Python import 排序
  - repo: https://github.com/pycqa/isort
    rev: 5.13.2
    hooks:
      - id: isort
        args: [--profile=black, --line-length=100]

  # Python 类型检查
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.8.0
    hooks:
      - id: mypy
        additional_dependencies: [types-all]
        args: [--ignore-missing-imports]

  # Ruff (Python linter)
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.9
    hooks:
      - id: ruff
        args: [--fix]

  # TypeScript/JavaScript
  - repo: https://github.com/pre-commit/mirrors-eslint
    rev: v8.56.0
    hooks:
      - id: eslint
        files: \.(ts|tsx|js|jsx)$
        types: [file]
        additional_dependencies:
          - eslint@8.56.0
          - typescript@5.3.3
          - '@typescript-eslint/parser@6.18.1'
          - '@typescript-eslint/eslint-plugin@6.18.1'

  # Prettier (前端代码格式化)
  - repo: https://github.com/pre-commit/mirrors-prettier
    rev: v3.1.0
    hooks:
      - id: prettier
        files: \.(ts|tsx|js|jsx|css|json|md|yaml)$

  # 通用检查
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-json
      - id: check-added-large-files
        args: [--maxkb=500]
      - id: check-merge-conflict
      - id: detect-private-key

default_language_version:
  python: python3.10
  node: 18.19.0
```

### 15.2 GitHub Actions 配置

**文件: `.github/workflows/ci.yml`**

```yaml
name: CI Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]

jobs:
  # Python 后端测试
  backend-test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15-alpine
        env:
          POSTGRES_USER: arctic
          POSTGRES_PASSWORD: arctic123
          POSTGRES_DB: arcticquant_test
        ports:
          - 5432:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
      redis:
        image: redis:7-alpine
        ports:
          - 6379:6379

    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'
          cache: 'pip'

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov pytest-asyncio

      - name: Run linting
        run: |
          pip install ruff black isort mypy
          ruff check backend/
          black --check backend/
          isort --check-only backend/

      - name: Run tests
        env:
          POSTGRES_HOST: localhost
          POSTGRES_PASSWORD: arctic123
          REDIS_HOST: localhost
        run: |
          pytest tests/backend/ -v --cov=backend --cov-report=xml

      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: ./coverage.xml

  # TypeScript 前端测试
  frontend-test:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: frontend

    steps:
      - uses: actions/checkout@v4

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '18'
          cache: 'npm'
          cache-dependency-path: frontend/package-lock.json

      - name: Install dependencies
        run: npm ci

      - name: Run linting
        run: npm run lint

      - name: Run type check
        run: npm run typecheck

      - name: Run tests
        run: npm run test -- --coverage

      - name: Build
        run: npm run build

  # Docker 构建测试
  docker-build:
    runs-on: ubuntu-latest
    needs: [backend-test, frontend-test]
    if: github.event_name == 'push'

    steps:
      - uses: actions/checkout@v4

      - name: Build backend image
        run: docker build -f docker/Dockerfile.backend -t arcticquant-backend .

      - name: Build frontend image
        run: docker build -f docker/Dockerfile.frontend -t arcticquant-frontend .
```

### 15.3 Makefile 配置

**文件: `Makefile`**

```makefile
.PHONY: help install dev test lint format clean docker-up docker-down

# 默认目标
help:
	@echo "ArcticQuant 开发命令"
	@echo ""
	@echo "Usage: make [target]"
	@echo ""
	@echo "Targets:"
	@echo "  install      安装所有依赖"
	@echo "  dev          启动开发环境"
	@echo "  backend      启动后端服务"
	@echo "  frontend     启动前端服务"
	@echo "  test         运行所有测试"
	@echo "  lint         运行代码检查"
	@echo "  format       格式化代码"
	@echo "  docker-up    启动 Docker 服务"
	@echo "  docker-down  停止 Docker 服务"
	@echo "  clean        清理临时文件"

# 安装依赖
install:
	pip install -r requirements.txt
	cd frontend && npm ci

# 启动开发环境 (后端 + 前端)
dev:
	@echo "启动开发环境..."
	docker-compose up -d postgres redis influxdb mongodb
	@sleep 3
	$(MAKE) -j2 backend frontend

# 启动后端
backend:
	uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000

# 启动前端
frontend:
	cd frontend && npm run dev

# 运行测试
test:
	pytest tests/ -v --cov=backend --cov-report=term-missing

test-backend:
	pytest tests/backend/ -v

test-frontend:
	cd frontend && npm run test

# 代码检查
lint:
	ruff check backend/
	cd frontend && npm run lint

# 格式化代码
format:
	black backend/
	isort backend/
	cd frontend && npm run format

# Docker 操作
docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-build:
	docker-compose build

docker-logs:
	docker-compose logs -f

# 数据库操作
db-migrate:
	alembic upgrade head

db-seed:
	psql -U arctic -d arcticquant -f scripts/seed.sql

# 清理
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	cd frontend && rm -rf node_modules dist .next 2>/dev/null || true
```

---

## 16. 附录

### 16.1 常用命令

```bash
# 启动开发环境
docker-compose up -d

# 运行后端
cd backend && uvicorn app.main:app --reload

# 运行前端
cd frontend && npm run dev

# 运行测试
pytest tests/ -v --cov=backend

# 训练模型
python scripts/train_models.py --model xgboost --start-date 2023-01-01

# 运行回测
python scripts/run_backtest.py --strategy factor --start 2024-01-01 --end 2024-12-31
```

### 16.2 API快速参考

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/v1/stocks` | GET | 获取股票列表 |
| `/api/v1/stocks/{code}/kline` | GET | 获取K线数据 |
| `/api/v1/ai/signals` | GET | 获取AI信号 |
| `/api/v1/trading/orders` | POST | 提交订单 |
| `/api/v1/trading/positions` | GET | 获取持仓 |
| `/api/v1/backtest/run` | POST | 运行回测 |

---

**文档版本历史**

| 版本 | 日期 | 作者 | 变更说明 |
|------|------|-----|----------|
| v1.0 | 2026-01-15 | AI | 初始实现计划 |
| v1.1 | 2026-01-22 | AI | 扩展为9阶段计划，添加test.rest、seed.sql、Makefile、CI/CD配置 |
