# 数据自动同步功能使用指南

## 功能概述

ArcticQuant 已实现完整的数据自动同步功能，支持从 Tushare 和 AKShare 数据源自动获取并存储A股市场数据。

## 数据存储位置

### PostgreSQL 数据库
- **stock_info** - 股票基本信息（代码、名称、行业等）
- **daily_kline** - 日K线数据（开高低收、成交量等）
- **factor_data** - 因子数据（技术指标、财务指标等）
- **trade_calendar** - 交易日历
- **financial_data** - 财务数据

### Redis 缓存
- **实时行情** - 交易时间内的实时价格、涨跌幅等（60秒过期）
- **K线缓存** - 最近查询的K线数据（5分钟过期）
- **因子缓存** - 最近计算的因子数据（10分钟过期）

## 自动同步任务

### 1. 实时行情同步
- **执行时间**: 交易时间内（9:30-15:00）每3分钟
- **数据源**: AKShare（免费，无需token）
- **存储位置**: Redis缓存（60秒过期）
- **任务名称**: `backend.tasks.data_tasks.sync_realtime_quotes`

### 2. 每日数据更新
- **执行时间**: 交易日收盘后 16:00
- **数据源**: Tushare（优先）或 AKShare（备用）
- **同步内容**:
  - 当日K线数据
  - 股票列表（每周一更新）
  - 交易日历（提前同步下个月）
- **任务名称**: `backend.tasks.data_tasks.update_daily_data`

### 3. 因子计算
- **执行时间**: 交易日收盘后 16:30
- **数据源**: 基于数据库中的K线数据
- **计算内容**: 50+ 技术指标因子
- **任务名称**: `backend.tasks.data_tasks.calculate_factors`

### 4. 数据清理
- **执行时间**: 每周一 3:00
- **清理内容**: 90天前的K线和因子数据
- **任务名称**: `backend.tasks.data_tasks.cleanup_expired_data`

### 5. 全量数据同步
- **执行方式**: 手动触发或初始化时
- **同步内容**: 股票列表、K线数据、交易日历
- **任务名称**: `backend.tasks.data_tasks.sync_market_data`

## 使用方法

### 启动 Celery Worker 和 Beat

```bash
# 启动 Celery Worker（处理任务）
celery -A backend.tasks worker -l INFO -Q data,models,trading

# 启动 Celery Beat（定时任务调度）
celery -A backend.tasks beat -l INFO
```

### 手动触发同步任务

```python
from backend.tasks.data_tasks import (
    sync_market_data,
    update_daily_data,
    sync_realtime_quotes,
    calculate_factors
)

# 全量同步
sync_market_data.delay()

# 更新当日数据
update_daily_data.delay()

# 同步实时行情
sync_realtime_quotes.delay()

# 计算因子
calculate_factors.delay()
```

### 通过 API 触发

```bash
# 全量同步（需要实现API端点）
curl -X POST http://localhost:8000/api/v1/admin/sync-data
```

## 配置说明

### 环境变量

在 `.env` 文件中配置：

```bash
# Tushare Token（可选，有token时优先使用Tushare）
TUSHARE_TOKEN=your-tushare-token

# 数据库配置
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=arctic
POSTGRES_PASSWORD=arctic123
POSTGRES_DB=arcticquant

# Redis配置
REDIS_HOST=localhost
REDIS_PORT=6379
```

### 数据源优先级

1. **Tushare** - 需要token，数据质量高，有API调用限制
2. **AKShare** - 免费，无需token，作为备用数据源

系统会自动在Tushare失败时切换到AKShare。

## 数据同步流程

```
交易日流程:
1. 9:00 - 盘前准备（同步持仓等）
2. 9:30-15:00 - 实时行情同步（每3分钟）
3. 16:00 - 收盘后数据更新（同步当日K线）
4. 16:30 - 因子计算（基于当日数据）
5. 17:00 - AI信号生成
6. 18:00 - 每日报告生成
```

## 监控和日志

### 查看任务状态

```bash
# 使用 Flower 监控（如果已启动）
# 访问 http://localhost:5555

# 查看任务日志
tail -f logs/celery.log
```

### 检查数据同步结果

```python
from backend.app.core.database import AsyncSessionLocal
from backend.app.models.stock import StockInfo, DailyKline
from sqlalchemy import select, func

# 检查股票数量
async with AsyncSessionLocal() as session:
    result = await session.execute(select(func.count(StockInfo.code)))
    stock_count = result.scalar()
    print(f"股票总数: {stock_count}")

# 检查最新K线数据日期
async with AsyncSessionLocal() as session:
    result = await session.execute(
        select(func.max(DailyKline.trade_date))
    )
    latest_date = result.scalar()
    print(f"最新K线日期: {latest_date}")
```

## 故障处理

### 数据同步失败

1. **检查数据源连接**
   - 确认 Tushare token 是否有效
   - 检查网络连接是否正常

2. **检查数据库连接**
   - 确认 PostgreSQL 是否运行
   - 检查数据库连接配置

3. **查看错误日志**
   ```bash
   tail -f logs/celery.log | grep ERROR
   ```

### 手动修复数据

```python
# 重新同步特定股票的数据
from backend.services.data_sync_service import data_sync_service
import asyncio

async def fix_stock_data(code: str):
    result = await data_sync_service.sync_daily_kline(
        codes=[code],
        trade_date=date.today()
    )
    print(result)

asyncio.run(fix_stock_data("600519.SH"))
```

## 性能优化

1. **批量处理**: 每次同步50只股票一批，避免API限流
2. **缓存机制**: 实时行情存储在Redis，减少数据库压力
3. **异步处理**: 使用异步IO提高并发性能
4. **数据清理**: 定期清理过期数据，保持数据库性能

## 注意事项

1. **API限流**: Tushare有调用频率限制，系统已实现限流机制
2. **交易日判断**: 自动同步只在交易日执行（周一到周五）
3. **数据延迟**: 实时行情可能有1-3分钟延迟（取决于数据源）
4. **存储空间**: 建议定期清理历史数据，避免数据库过大

## 下一步优化

- [ ] 实现分钟K线数据同步（InfluxDB）
- [ ] 实现Tick数据同步（Level2行情）
- [ ] 添加数据质量检查
- [ ] 实现数据同步状态监控面板
- [ ] 支持多数据源对比验证
