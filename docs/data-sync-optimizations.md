# 数据同步优化功能说明

## ✅ 已实现的优化功能

### 1. 数据质量检查 (`backend/services/data_quality_checker.py`)

自动检查数据质量问题，包括：

#### 价格异常检查
- **涨跌幅异常**: 检测涨跌幅超过15%的异常情况
- **价格逻辑错误**: 检查开高低收的逻辑关系（high >= max(open, close), low <= min(open, close)）
- **价格合理性**: 验证最高价 >= 最低价

#### 成交量异常检查
- **Z-score检测**: 使用统计学方法检测异常成交量
- **缺失值检查**: 检测成交量为0或缺失的情况
- **阈值**: 默认3倍标准差，可配置

#### 数据完整性检查
- **必需字段检查**: 验证 trade_date, open, high, low, close, volume 等必需字段
- **空数据检查**: 检测数据是否为空

#### 数据一致性检查
- **前收盘价一致性**: 检查与前一日收盘价的连续性
- **数据连续性**: 验证时间序列数据的连续性

**使用示例**:
```python
from backend.services.data_quality_checker import data_quality_checker
import pandas as pd

# 检查数据质量
result = data_quality_checker.check_all(df, code="600519.SH")
print(f"质量等级: {result['quality_level']}")
print(f"问题数量: {result['total_issues']}")
```

### 2. InfluxDB 分钟K线同步 (`backend/services/influxdb_service.py`)

支持分钟级K线数据存储到 InfluxDB：

#### 功能特性
- **分钟K线存储**: 支持1分钟、5分钟、15分钟、30分钟、60分钟K线
- **批量写入**: 高效的批量数据写入
- **数据查询**: 支持时间范围查询
- **自动重连**: 连接失败时自动处理

#### 使用示例
```python
from backend.services.influxdb_service import influxdb_service

# 初始化连接
await influxdb_service.initialize()

# 写入分钟K线
influxdb_service.write_minute_kline(
    code="600519.SH",
    timestamp=datetime.now(),
    data={
        "open": 1850.0,
        "high": 1855.0,
        "low": 1848.0,
        "close": 1852.0,
        "volume": 1000000,
        "amount": 1852000000,
    }
)

# 查询分钟K线
kline_data = influxdb_service.query_minute_kline(
    code="600519.SH",
    start_time=datetime.now() - timedelta(hours=1),
    end_time=datetime.now(),
    limit=100
)
```

### 3. 多数据源对比验证 (`backend/services/data_validation_service.py`)

对比 Tushare 和 AKShare 的数据一致性：

#### 验证内容
- **价格对比**: 对比开高低收价格
- **成交量对比**: 对比成交量和成交额
- **容差设置**: 默认1%容差，可配置
- **批量验证**: 支持批量验证多只股票

#### 使用示例
```python
from backend.services.data_validation_service import data_validation_service

# 单只股票验证
result = await data_validation_service.compare_daily_kline(
    code="600519.SH",
    trade_date=date.today(),
    tolerance=0.01  # 1%容差
)

# 批量验证
result = await data_validation_service.batch_validate(
    codes=["600519.SH", "000001.SZ"],
    trade_date=date.today()
)
```

### 4. 数据同步状态监控 API (`backend/app/api/v1/admin.py`)

提供RESTful API监控数据同步状态：

#### API端点

**获取同步状态**
```bash
GET /api/v1/admin/sync-status
```

响应示例:
```json
{
  "last_sync_time": "2026-01-23T16:00:00",
  "total_stocks": 5000,
  "latest_kline_date": "2026-01-23",
  "sync_health": "healthy",
  "issues": []
}
```

**获取告警列表**
```bash
GET /api/v1/admin/alerts?alert_type=data_sync_failed&limit=50
```

**手动触发同步**
```bash
POST /api/v1/admin/sync/trigger?sync_type=full
POST /api/v1/admin/sync/trigger?sync_type=daily
POST /api/v1/admin/sync/trigger?sync_type=realtime&codes=600519.SH,000001.SZ
```

**数据验证**
```bash
POST /api/v1/admin/validate?codes=600519.SH&codes=000001.SZ&trade_date=2026-01-23
```

**数据质量检查**
```bash
GET /api/v1/admin/quality-check/600519.SH?trade_date=2026-01-23
```

### 5. 告警服务 (`backend/services/alert_service.py`)

完整的告警系统，支持多种告警类型和级别：

#### 告警类型
- **DATA_SYNC_FAILED**: 数据同步失败
- **DATA_QUALITY_ISSUE**: 数据质量问题
- **DATA_SOURCE_DOWN**: 数据源不可用
- **DATA_VALIDATION_FAILED**: 数据验证失败
- **STORAGE_FULL**: 存储空间不足

#### 告警级别
- **INFO**: 信息级别
- **WARNING**: 警告级别
- **ERROR**: 错误级别
- **CRITICAL**: 严重级别

#### 使用示例
```python
from backend.services.alert_service import alert_service, AlertType, AlertLevel

# 发送告警
await alert_service.send_alert(
    alert_type=AlertType.DATA_SYNC_FAILED,
    level=AlertLevel.ERROR,
    message="数据同步失败",
    details={"task": "update_daily_data", "error": "Connection timeout"},
)

# 获取最近告警
alerts = await alert_service.get_recent_alerts(limit=50)
```

## 🔄 自动任务配置

### 新增定时任务

1. **分钟K线同步** (每5分钟，交易时间)
   - 任务: `sync_minute_kline`
   - 时间: 9:30-15:00，每5分钟
   - 同步活跃股票的前10只

2. **数据源验证** (每日16:15)
   - 任务: `validate_data_sources`
   - 对比Tushare和AKShare数据一致性

### 增强的现有任务

1. **每日数据更新** - 已集成数据质量检查
2. **实时行情同步** - 已集成告警功能
3. **全量数据同步** - 已集成数据验证

## 📊 监控和告警

### 监控指标

- **同步健康状态**: healthy / warning / error
- **数据延迟天数**: 最新K线日期与当前日期的差值
- **同步成功率**: 成功同步的股票数量占比
- **数据质量评分**: 基于质量检查结果

### 告警触发条件

1. **数据同步失败**: 任务执行失败时自动告警
2. **数据质量问题**: 发现ERROR级别问题时告警
3. **数据源不一致**: 验证发现不一致时告警
4. **数据延迟**: 数据延迟超过2天时告警

## 🚀 使用指南

### 1. 启动服务

```bash
# 启动后端服务
./start_backend.sh

# 启动 Celery Worker 和 Beat
./scripts/start_celery.sh
```

### 2. 查看同步状态

```bash
# 通过API查看
curl http://localhost:8000/api/v1/admin/sync-status

# 查看告警
curl http://localhost:8000/api/v1/admin/alerts
```

### 3. 手动触发同步

```bash
# 全量同步
curl -X POST "http://localhost:8000/api/v1/admin/sync/trigger?sync_type=full"

# 实时行情同步
curl -X POST "http://localhost:8000/api/v1/admin/sync/trigger?sync_type=realtime"
```

### 4. 数据质量检查

```bash
# 检查指定股票的数据质量
curl "http://localhost:8000/api/v1/admin/quality-check/600519.SH?trade_date=2026-01-23"
```

### 5. 数据源验证

```bash
# 验证多只股票的数据一致性
curl -X POST "http://localhost:8000/api/v1/admin/validate?codes=600519.SH&codes=000001.SZ"
```

## 📈 性能优化

1. **批量处理**: 数据同步采用批量处理，每批50只股票
2. **异步IO**: 所有数据操作使用异步IO提高性能
3. **缓存机制**: 实时行情缓存60秒，减少数据库压力
4. **限流保护**: API调用间隔0.1秒，避免触发限流
5. **增量更新**: 只同步需要更新的数据，减少不必要的数据传输

## 🔧 配置说明

### InfluxDB 配置

在 `.env` 文件中配置：

```bash
INFLUXDB_URL=http://localhost:8086
INFLUXDB_TOKEN=your-token
INFLUXDB_ORG=arcticquant
INFLUXDB_BUCKET=market_data
```

### 数据质量检查配置

可以在代码中调整阈值：

```python
# 价格异常阈值（默认15%）
threshold_pct = 0.15

# 成交量异常阈值（默认3倍标准差）
threshold_std = 3.0
```

### 告警配置

告警存储在Redis中，保留最近100条，24小时过期。

## 📝 注意事项

1. **InfluxDB**: 分钟K线数据需要InfluxDB运行，如果未运行会跳过
2. **数据质量**: 质量检查会在同步时自动执行，发现问题会记录告警
3. **数据验证**: 验证任务会对比两个数据源，发现不一致会告警
4. **性能影响**: 质量检查和验证会增加同步时间，但能保证数据质量

## 🎯 下一步计划

- [ ] 实现邮件/微信/短信告警渠道
- [ ] 添加数据质量评分系统
- [ ] 实现数据修复建议
- [ ] 添加数据同步性能监控
- [ ] 实现数据源自动切换策略
