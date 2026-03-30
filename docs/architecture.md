# ArcticQuant Architecture Documentation

> **Last Updated**: 2026-01-22

This document describes the system architecture, data flow, and key design decisions for the ArcticQuant quantitative trading platform.

## System Overview

ArcticQuant is an AI-powered quantitative trading platform designed for the Chinese A-shares market. It combines traditional quantitative methods (XGBoost multi-factor analysis) with deep learning (LSTM trend prediction) and NLP (FinBERT sentiment analysis) to generate trading signals.

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           ArcticQuant System                             │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                        Frontend Layer                            │    │
│  │    React + TypeScript + Vite | Lightweight Charts | Zustand     │    │
│  └─────────────────────────────────────────────────────────────────┘    │
│                                    │                                     │
│                                    ▼                                     │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                     API Gateway (Nginx)                          │    │
│  │         Reverse Proxy | SSL Termination | Load Balancing        │    │
│  └─────────────────────────────────────────────────────────────────┘    │
│                                    │                                     │
│                                    ▼                                     │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                     Backend Layer (FastAPI)                      │    │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │    │
│  │  │ Stocks   │ │ Trading  │ │   AI     │ │   Backtest       │   │    │
│  │  │   API    │ │   API    │ │   API    │ │      API         │   │    │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘   │    │
│  │              │              │              │                    │    │
│  │              └──────────────┼──────────────┘                    │    │
│  │                             ▼                                    │    │
│  │              ┌─────────────────────────────┐                    │    │
│  │              │     Skills Framework        │                    │    │
│  │              │  (Central Orchestration)    │                    │    │
│  │              └─────────────────────────────┘                    │    │
│  └─────────────────────────────────────────────────────────────────┘    │
│                                    │                                     │
│         ┌──────────────────────────┼──────────────────────────┐         │
│         ▼                          ▼                          ▼         │
│  ┌─────────────┐          ┌─────────────┐          ┌─────────────┐    │
│  │    Redis    │          │  Celery     │          │  WebSocket  │    │
│  │  (Cache)    │          │  (Tasks)    │          │  (Real-time)│    │
│  └─────────────┘          └─────────────┘          └─────────────┘    │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                      Database Layer                              │    │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │    │
│  │  │ PostgreSQL  │  │  InfluxDB   │  │        MongoDB          │  │    │
│  │  │ (Relational)│  │ (Time Series│  │   (Documents/News)      │  │    │
│  │  └─────────────┘  └─────────────┘  └─────────────────────────┘  │    │
│  └─────────────────────────────────────────────────────────────────┘    │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                      External Services                           │    │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │    │
│  │  │   Tushare   │  │   AKShare   │  │    Broker APIs          │  │    │
│  │  │ (Data API)  │  │ (Backup)    │  │  (QMT/XTP/CTP)          │  │    │
│  │  └─────────────┘  └─────────────┘  └─────────────────────────┘  │    │
│  └─────────────────────────────────────────────────────────────────┘    │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Frontend Layer

| Component | Technology | Purpose |
|-----------|------------|---------|
| Framework | React 18+ | UI Library |
| Language | TypeScript 5+ | Type Safety |
| Build Tool | Vite | Fast Development |
| Charts | Lightweight Charts | K-line, Line Charts |
| State | Zustand | Global State Management |
| HTTP Client | Axios | API Communication |
| WebSocket | Native WebSocket | Real-time Updates |

**Key Features:**
- Responsive Dashboard with market overview
- Real-time K-line charts with technical indicators
- AI signal visualization
- Paper trading simulation interface
- Backtesting results analysis

### 2. Backend Layer

#### FastAPI Application Structure

```
backend/app/
├── main.py                 # Application entry point
├── config.py              # Settings management
├── deps.py                # Dependency injection
├── api/
│   └── v1/
│       ├── stocks.py      # Stock data endpoints
│       ├── trading.py     # Trading operations
│       ├── ai.py          # AI signal endpoints
│       ├── backtest.py    # Backtesting endpoints
│       └── websocket.py   # WebSocket handlers
├── models/                # Pydantic models
├── services/              # Business logic
└── core/
    ├── database.py        # Database connections
    ├── cache.py           # Redis caching
    └── security.py        # Authentication
```

#### Skills Framework

The Skills Framework is the central orchestration layer that provides a unified mechanism for executing capabilities:

```
backend/skills/
├── base.py               # BaseSkill abstract class
├── registry.py           # Skill discovery and registration
├── dispatcher.py         # Execution orchestrator
├── config.py             # Configuration management
└── data/                 # Data Skills
├── ai/                   # AI Skills
├── trading/              # Trading Skills
├── analysis/             # Analysis Skills
└── visualization/        # Visualization Skills
```

**Execution Patterns:**
- Single execution: `skill_dispatcher.execute(skill_name, params)`
- Chain execution: Sequential skill execution with data flow
- Parallel execution: Concurrent skill execution

### 3. AI Models

#### Model Architecture

```
backend/ai/
├── agents/
│   ├── base.py           # Agent base class
│   ├── factor_agent.py   # XGBoost-based scoring
│   ├── lstm_agent.py     # LSTM trend prediction
│   ├── sentiment_agent.py # FinBERT sentiment
│   ├── risk_agent.py     # Risk management
│   ├── execution_agent.py # Order execution
│   └── consensus_engine.py # Weighted voting
└── models/
    ├── xgboost/          # Multi-factor model
    ├── lstm/             # Trend prediction model
    └── sentiment/        # Sentiment analysis model
```

#### Consensus Engine

The consensus engine aggregates signals from multiple agents using weighted voting:

```
Agent Weights:
- FactorAgent: 35% (XGBoost factor scores)
- LSTMAgent: 35% (LSTM trend prediction)
- SentimentAgent: 30% (FinBERT sentiment)

Decision Rules:
- Score >= 0.6: BUY
- Score <= 0.4: SELL
- 0.4 < Score < 0.6: HOLD
- Threshold: 0.6 (minimum confidence to trigger signal)
```

### 4. Data Layer

#### Database Configuration

| Database | Purpose | Key Use Cases |
|----------|---------|---------------|
| PostgreSQL | Relational Data | Users, trades, signals, backtest results |
| InfluxDB | Time Series | Market data (OHLCV), tick data |
| MongoDB | Documents | News, research notes, reports |
| Redis | Cache/Queue | API caching, Celery broker, real-time data |

#### Cache Strategy

| Cache Type | TTL | Data |
|------------|-----|------|
| Stock Quote | 60s | Current price, change, volume |
| Stock Kline | 5min | OHLCV data |
| Stock Factors | 10min | Computed factor values |
| AI Signals | 5min | Generated signals |
| Market Summary | 30s | Market indices, up/down count |

### 5. Async Task System (Celery)

#### Task Queues

| Queue | Purpose | Priority |
|-------|---------|----------|
| data | Data fetching, factor calculation | High |
| models | Model training, retraining | Low (scheduled) |
| trading | Trade execution, sync | Medium |

#### Scheduled Tasks

| Task | Schedule | Description |
|------|----------|-------------|
| `update_daily_data` | 16:00 daily | Fetch end-of-day data |
| `calculate_factors` | 16:30 daily | Compute all factors |
| `train_all_models` | 02:00 Sunday | Weekly model retraining |
| `check_model_updates` | 06:00 daily | Check model status |

## Data Flow

### 1. Stock Data Flow

```
Tushare/AKShare → Collectors → Processors → Factor Calculator → Database
                     │              │              │
                     └──────────────┴──────────────┘
                                    │
                                    ▼
                          Redis Cache Layer
                                    │
                                    ▼
                           API Endpoints
                                    │
                                    ▼
                           Frontend Display
```

### 2. AI Signal Generation Flow

```
Stock Data ──┐
             ├──► FactorAgent ─┐
News Data ───┤                 │
             ├──► LSTMAgent ───┼──► Consensus ──► Signal
             │                 │      Engine
             └──► Sentiment───┘
                   Agent
                       │
                       ▼
                  AI Signals API
                       │
                       ▼
                 Redis Cache (5min)
                       │
                       ▼
                 Frontend Display
```

### 3. Trading Flow

```
Signal API → Order Manager → Risk Check → Broker Adapter → Execution
              │                 │            │
              ▼                 ▼            ▼
         Order Status      Position     Broker Response
         Management        Limits
              │                 │
              ▼                 ▼
         Trade History    Risk Alerts
```

## API Endpoints

### REST API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/stocks/` | GET | List stocks |
| `/api/v1/stocks/{code}` | GET | Stock details |
| `/api/v1/stocks/{code}/quote` | GET | Real-time quote |
| `/api/v1/stocks/{code}/kline` | GET | K-line data |
| `/api/v1/stocks/{code}/factors` | GET | Factor values |
| `/api/v1/trading/positions` | GET | Portfolio positions |
| `/api/v1/trading/orders` | POST | Create order |
| `/api/v1/ai/signal` | POST | Get AI signal |
| `/api/v1/backtest/run` | POST | Run backtest |
| `/health` | GET | Health check |

### WebSocket

| Endpoint | Description |
|----------|-------------|
| `/ws/quotes` | Real-time quote updates |
| `/ws/signals` | AI signal notifications |

## Configuration

### Environment Variables

```bash
# Database
POSTGRES_PASSWORD=xxx
INFLUXDB_TOKEN=xxx
MONGODB_PASSWORD=xxx

# API Keys
TUSHARE_TOKEN=xxx

# Application
DEBUG=false
ENVIRONMENT=production

# JWT
JWT_SECRET_KEY=xxx
```

### YAML Configuration Files

| File | Purpose |
|------|---------|
| `configs/settings.yaml` | Application settings |
| `configs/factors.yaml` | Factor definitions (50+ factors) |
| `configs/risk_control.yaml` | Risk parameters |
| `docker-compose.yml` | Development environment |
| `docker-compose.prod.yml` | Production environment |

## Deployment

### Development

```bash
docker-compose -f docker-compose.dev.yml up -d
```

### Production

```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Health Checks

- API: `http://localhost:8000/health`
- API Docs: `http://localhost:8000/docs`
- Flower: `http://localhost:5555`

## Security

- JWT-based authentication
- Redis connection with password
- Database isolation by network
- HTTPS via Nginx (production)
- Security headers (XSS protection, CORS)

## Performance Considerations

1. **Caching**: Redis caching for frequently accessed data
2. **Async I/O**: FastAPI async endpoints
3. **Database Indexing**: Optimized PostgreSQL indexes
4. **Connection Pooling**: SQLAlchemy connection pools
5. **WebSocket**: Efficient real-time updates
6. **Background Tasks**: Celery for long-running operations
