# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ArcticQuant (北极量化) is an AI-powered quantitative trading platform for Chinese A-shares market. The project combines:
- XGBoost multi-factor stock selection (50+ factors)
- LSTM stock price trend classification (3-class: up/down/sideways)
- FinBERT-based news sentiment analysis
- Multi-agent AI trading system with consensus decision engine

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3.10+, FastAPI 0.100+ |
| Frontend | React 18+, TypeScript 5+, Vite |
| AI/ML | PyTorch 2.0+, XGBoost 2.0+, Transformers |
| Databases | PostgreSQL 15, InfluxDB 2.7+, MongoDB 7.0+ |
| Cache/Queue | Redis 7.0+, Celery 5.3+ |
| Desktop | Electron |

## Project Structure

```
ArcticQuant/
├── backend/
│   ├── skills/          # Skills framework - central orchestration
│   ├── app/             # FastAPI application (api/, models/, services/, core/)
│   ├── ai/              # AI models (agents/, xgboost/, lstm/, sentiment/)
│   ├── data/            # Data processing (collectors/, processors/, factors/)
│   ├── trading/         # Trading system (engine/, brokers/, backtest/)
│   └── tasks/           # Celery async tasks
├── frontend/            # React + TypeScript + Vite
├── desktop/             # Electron desktop client
├── configs/             # YAML configuration files
├── models/              # Pre-trained ML models storage
├── data/                # Data storage (raw/, processed/, factors/)
├── notebooks/           # Jupyter notebooks for research
└── deployments/         # Docker Compose configurations
```

## Architecture

### Skills Framework
Central orchestration mechanism at `backend/skills/`. All capabilities are organized as skills:
- **DataSkills**: Stock data fetching, factor calculation, news collection
- **AISkills**: Factor agent, LSTM agent, sentiment agent, consensus engine
- **TradingSkills**: Backtesting, paper trading, order management
- **AnalysisSkills**: Factor analysis, performance analysis
- **VisualizationSkills**: Chart generation, report generation

### AI Agent Swarm
Located at `backend/ai/agents/`:
- **FactorAgent**: XGBoost scoring based on 50+ factors
- **LSTMAgent**: Trend prediction (up/down/sideways)
- **SentimentAgent**: News sentiment analysis using FinBERT
- **RiskAgent**: Risk management and position sizing
- **ExecutionAgent**: Trade execution
- **ConsensusEngine**: Weighted voting decision aggregation (threshold: 0.6)

### Data Flow
1. Collectors (Tushare/AKShare) → Raw data
2. Processors → Clean, normalize, adjust (复权)
3. Factor library → Calculate 50+ factors across 6 categories
4. AI models → Generate predictions
5. Consensus engine → Aggregate signals
6. Trading engine → Execute orders

## Development Phases

The project follows a 5-phase implementation plan documented in `docs/0002-implementation-plan.md`:
1. **Phase 1**: Infrastructure (project setup, databases, data collection, basic API)
2. **Phase 2**: AI Models (XGBoost, LSTM, sentiment analysis)
3. **Phase 3**: Trading System (backtesting, paper trading, broker integration)
4. **Phase 4**: Visualization & Frontend (dashboard, real-time monitoring)
5. **Phase 5**: Deployment & Operations

## Configuration

Key configuration files (to be created in `configs/`):
- `config.yaml` - Main application settings
- `skills_config.yaml` - Skills framework configuration
- `factors.yaml` - Factor definitions (50+ factors across 6 categories)
- `risk_control.yaml` - Risk parameters (position limits, stop-loss, etc.)

### Risk Control Parameters (from spec)
```yaml
max_position_ratio: 0.8     # Max total position
single_stock_max: 0.1       # Max per stock
sector_max: 0.3             # Max per sector
take_profit: 0.15           # Take profit threshold
stop_loss: 0.08             # Stop loss threshold
daily_loss_limit: 0.03      # Daily loss limit
```

## Key Design Decisions

1. **Multi-database architecture**: PostgreSQL for relational data, InfluxDB for time-series market data, MongoDB for unstructured news data
2. **Event-driven backtesting**: Simulates real trading conditions with slippage, commission, and stamp duty
3. **Broker adapters**: Abstraction layer supporting MiniQMT, XTP, CTP for live trading
4. **WebSocket for real-time**: Push-based updates for quotes and signals

## Data Sources

- **Tushare**: Primary data source (requires API token)
- **AKShare**: Secondary/backup data source (free)
- News sources for sentiment: Sina Finance, East Money, etc.
