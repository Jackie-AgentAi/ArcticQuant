# ArcticQuant API Documentation

> **Last Updated**: 2026-01-22

This document provides detailed API documentation for the ArcticQuant backend.

## Base URLs

| Environment | URL |
|-------------|-----|
| Development | `http://localhost:8000` |
| Production | `https://api.arcticquant.com` |
| API Docs | `http://localhost:8000/docs` |
| ReDoc | `http://localhost:8000/redoc` |

## Authentication

All API endpoints (except health check) require JWT authentication.

### Login

```http
POST /api/v1/auth/login
Content-Type: application/json

{
    "username": "user@example.com",
    "password": "your_password"
}
```

**Response:**

```json
{
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "expires_in": 3600
}
```

### Using the Token

Include the token in the Authorization header:

```http
Authorization: Bearer <access_token>
```

## Stocks API

### List Stocks

```http
GET /api/v1/stocks/
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `limit` | int | 100 | Maximum results |
| `offset` | int | 0 | Pagination offset |
| `market` | str | None | Filter by market (sh/sz) |

**Response:**

```json
{
    "stocks": [
        {
            "code": "600000.SH",
            "name": "浦发银行",
            "market": "sh",
            "list_date": "1999-11-10"
        }
    ],
    "total": 5000,
    "limit": 100,
    "offset": 0
}
```

### Get Stock Details

```http
GET /api/v1/stocks/{code}
```

**Response:**

```json
{
    "code": "600000.SH",
    "name": "浦发银行",
    "fullname": "上海浦东发展银行股份有限公司",
    "market": "sh",
    "exchange": "SSE",
    "list_date": "1999-11-10",
    "delist_date": null,
    "ipo_date": "1999-11-10",
    "province": "上海",
    "city": "上海",
    "area": "华东",
    "industry": "银行",
    "status": "L"
}
```

### Get Stock Quote

```http
GET /api/v1/stocks/{code}/quote
```

**Response:**

```json
{
    "code": "600000.SH",
    "name": "浦发银行",
    "price": 11.25,
    "open": 11.15,
    "high": 11.35,
    "low": 11.10,
    "close": 11.25,
    "pre_close": 11.20,
    "change": 0.05,
    "change_percent": 0.45,
    "volume": 15420000,
    "amount": 173475000,
    "turnover_rate": 0.52,
    "timestamp": "2026-01-22T15:00:00"
}
```

### Get Stock K-line Data

```http
GET /api/v1/stocks/{code}/kline
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `start_date` | date | Required | Start date (YYYY-MM-DD) |
| `end_date` | date | Required | End date (YYYY-MM-DD) |
| `freq` | str | daily | Frequency (daily/weekly/monthly) |

**Response:**

```json
{
    "code": "600000.SH",
    "freq": "daily",
    "data": [
        {
            "trade_date": "2024-01-02",
            "open": 10.50,
            "high": 10.75,
            "low": 10.45,
            "close": 10.60,
            "volume": 25000000,
            "amount": 265000000,
            "adj_factor": 1.0000
        }
    ]
}
```

### Get Stock Factors

```http
GET /api/v1/stocks/{code}/factors
```

**Response:**

```json
{
    "code": "600000.SH",
    "factors": {
        "value": {
            "pe_ratio": 6.5,
            "pb_ratio": 0.8,
            "ps_ratio": 1.2,
            "pcf_ratio": 5.5
        },
        "growth": {
            "revenue_growth": 0.12,
            "profit_growth": 0.08,
            "eps_growth": 0.10
        },
        "quality": {
            "roe": 0.12,
            "gross_margin": 0.35,
            "net_profit_margin": 0.28
        },
        "momentum": {
            "return_1m": 0.03,
            "return_3m": 0.08,
            "return_6m": 0.15
        },
        "volatility": {
            "std_20d": 0.02,
            "beta": 1.1
        },
        "technical": {
            "ma5": 11.20,
            "ma10": 11.10,
            "ma20": 10.95,
            "rsi": 65,
            "macd": 0.15
        }
    }
}
```

### Search Stocks

```http
GET /api/v1/stocks/search
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `q` | str | Search query (name or code) |

**Response:**

```json
{
    "results": [
        {
            "code": "600000.SH",
            "name": "浦发银行",
            "match_type": "name"
        }
    ]
}
```

### Get Market Summary

```http
GET /api/v1/stocks/market/summary
```

**Response:**

```json
{
    "timestamp": "2026-01-22T15:00:00",
    "indices": {
        "sh000001": {
            "name": "上证指数",
            "close": 3200.50,
            "change": 0.45
        },
        "sz399001": {
            "name": "深证成指",
            "close": 11000.25,
            "change": -0.23
        }
    },
    "total_market_cap": 85000000000000,
    "up_count": 1850,
    "down_count": 2100,
    "unchanged_count": 150
}
```

## Trading API

### Get Positions

```http
GET /api/v1/trading/positions
```

**Response:**

```json
{
    "positions": [
        {
            "code": "600000.SH",
            "name": "浦发银行",
            "quantity": 1000,
            "available": 1000,
            "cost_price": 10.50,
            "current_price": 11.25,
            "pnl": 750.0,
            "pnl_percent": 7.14
        }
    ],
    "total_value": 11250000,
    "total_cost": 10500000,
    "total_pnl": 750000,
    "cash": 5000000
}
```

### Create Order

```http
POST /api/v1/trading/orders
Content-Type: application/json

{
    "code": "600000.SH",
    "order_type": "limit",
    "side": "buy",
    "quantity": 100,
    "price": 11.20
}
```

**Order Types:**
- `limit`: Limit order
- `market`: Market order
- `stop`: Stop order

**Response:**

```json
{
    "order_id": "ord_abc123",
    "code": "600000.SH",
    "order_type": "limit",
    "side": "buy",
    "quantity": 100,
    "price": 11.20,
    "status": "pending",
    "created_at": "2026-01-22T15:00:00"
}
```

### Get Orders

```http
GET /api/v1/trading/orders
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `status` | str | Filter by status (pending/filled/cancelled) |
| `limit` | int | Maximum results |
| `offset` | int | Pagination offset |

**Response:**

```json
{
    "orders": [
        {
            "order_id": "ord_abc123",
            "code": "600000.SH",
            "side": "buy",
            "quantity": 100,
            "price": 11.20,
            "filled_quantity": 0,
            "status": "pending",
            "created_at": "2026-01-22T15:00:00"
        }
    ],
    "pending_count": 2,
    "filled_count": 15,
    "cancelled_count": 3
}
```

### Cancel Order

```http
DELETE /api/v1/trading/orders/{order_id}
```

**Response:**

```json
{
    "order_id": "ord_abc123",
    "status": "cancelled",
    "cancelled_at": "2026-01-22T15:05:00"
}
```

### Get Portfolio Summary

```http
GET /api/v1/trading/portfolio
```

**Response:**

```json
{
    "total_value": 16250000,
    "total_cost": 15500000,
    "total_pnl": 750000,
    "total_pnl_percent": 4.84,
    "positions": [...],
    "cash": 5000000,
    "day_pnl": 25000,
    "day_pnl_percent": 0.15
}
```

## AI Signals API

### Get AI Signal

```http
POST /api/v1/ai/signal
Content-Type: application/json

{
    "code": "600000.SH",
    "include_news": false
}
```

**Response:**

```json
{
    "code": "600000.SH",
    "final_score": 0.72,
    "final_recommendation": "BUY",
    "confidence": 0.85,
    "threshold_met": true,
    "agents": {
        "factor": {
            "score": 0.75,
            "recommendation": "BUY"
        },
        "lstm": {
            "score": 0.70,
            "recommendation": "BUY"
        },
        "sentiment": {
            "score": 0.68,
            "recommendation": "HOLD"
        }
    }
}
```

### Batch Get Signals

```http
POST /api/v1/ai/signals/batch
Content-Type: application/json

{
    "codes": ["600000.SH", "000001.SZ", "000002.SZ"]
}
```

**Response:**

```json
[
    {
        "code": "600000.SH",
        "final_score": 0.72,
        "final_recommendation": "BUY",
        "confidence": 0.85,
        "threshold_met": true
    },
    {
        "code": "000001.SZ",
        "final_score": 0.45,
        "final_recommendation": "HOLD",
        "confidence": 0.70,
        "threshold_met": false
    }
]
```

### Get Model Status

```http
GET /api/v1/ai/models/status
```

**Response:**

```json
{
    "xgboost_factor": {
        "status": "ready",
        "version": "1.0.0",
        "last_update": "2026-01-20",
        "metrics": {
            "accuracy": 0.72,
            "precision": 0.70,
            "recall": 0.75
        }
    },
    "lstm_trend": {
        "status": "ready",
        "version": "1.0.0",
        "last_update": "2026-01-20"
    },
    "finbert_sentiment": {
        "status": "ready",
        "version": "1.0.0",
        "last_update": "2026-01-20"
    }
}
```

### Retrain Models

```http
POST /api/v1/ai/models/retrain
```

**Response:**

```json
{
    "status": "training_started",
    "task_id": "task_xyz789",
    "message": "模型训练任务已提交"
}
```

## Backtest API

### Run Backtest

```http
POST /api/v1/backtest/run
Content-Type: application/json

{
    "start_date": "2024-01-01",
    "end_date": "2024-12-31",
    "initial_capital": 1000000,
    "strategy_type": "ai_consensus"
}
```

**Response:**

```json
{
    "backtest_id": "bt_abc123",
    "status": "completed",
    "total_return": 18.5,
    "annual_return": 18.5,
    "volatility": 15.2,
    "sharpe_ratio": 1.22,
    "max_drawdown": 8.5,
    "final_nav": 1185000,
    "total_trades": 156,
    "win_rate": 0.55,
    "daily_records": [...]
}
```

### Optimize Parameters

```http
POST /api/v1/backtest/optimize
Content-Type: application/json

{
    "start_date": "2024-01-01",
    "end_date": "2024-12-31",
    "param_grid": {
        "commission_rate": [0.0001, 0.0003, 0.0005],
        "slippage": [0.001, 0.002, 0.003]
    },
    "metric": "sharpe_ratio"
}
```

**Response:**

```json
{
    "status": "completed",
    "best_params": {
        "commission_rate": 0.0003,
        "slippage": 0.001
    },
    "best_score": 1.35,
    "total_combinations": 9,
    "time_elapsed": "45.2s"
}
```

### Get Backtest History

```http
GET /api/v1/backtest/history
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `limit` | int | Maximum results (1-50) |

**Response:**

```json
{
    "total": 10,
    "results": [
        {
            "backtest_id": "bt_001",
            "start_date": "2024-01-01",
            "end_date": "2024-12-31",
            "total_return": 18.5,
            "created_at": "2026-01-22T10:00:00"
        }
    ]
}
```

## WebSocket API

### Connect

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/quotes');
```

### Subscribe to Quotes

```javascript
// Subscribe
ws.send(JSON.stringify({
    action: 'subscribe',
    codes: ['600000.SH', '000001.SZ']
}));

// Unsubscribe
ws.send(JSON.stringify({
    action: 'unsubscribe',
    codes: ['600000.SH']
}));
```

### Receive Quotes

```json
{
    "type": "quote",
    "data": {
        "code": "600000.SH",
        "price": 11.25,
        "change": 0.05,
        "timestamp": "2026-01-22T15:00:00"
    }
}
```

## Error Handling

### Error Response Format

```json
{
    "detail": "Error message description",
    "code": "ERROR_CODE"
}
```

### Common Error Codes

| Code | Status | Description |
|------|--------|-------------|
| `INVALID_TOKEN` | 401 | Invalid or expired token |
| `NOT_FOUND` | 404 | Resource not found |
| `VALIDATION_ERROR` | 422 | Request validation failed |
| `INTERNAL_ERROR` | 500 | Server internal error |

## Rate Limiting

| Endpoint | Rate Limit |
|----------|------------|
| General API | 100 requests/minute |
| Backtest | 10 requests/minute |
| AI Signal | 60 requests/minute |

## Health Check

```http
GET /health
```

**Response:**

```json
{
    "status": "healthy",
    "version": "1.0.0",
    "timestamp": "2026-01-22T15:00:00"
}
```

### Probe Endpoints

- **Liveness**: `GET /health/live` - Returns 200 if process is running
- **Readiness**: `GET /health/ready` - Returns 200 if all dependencies are ready
