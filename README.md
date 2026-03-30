# ArcticQuant (北极量化)

AI-Powered Quantitative Trading Platform for Chinese A-Shares Market

## Features

- **XGBoost Multi-Factor Stock Selection**: 50+ factors across 6 categories
- **LSTM Trend Classification**: 3-class prediction (up/down/sideways)
- **FinBERT Sentiment Analysis**: News-based market sentiment
- **AI Agent Swarm**: Multi-agent consensus decision engine
- **Event-driven Backtesting**: Realistic simulation with slippage and fees
- **Real-time Trading**: Paper trading and live broker integration

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3.10+, FastAPI |
| Frontend | React 18+, TypeScript, Vite |
| AI/ML | PyTorch, XGBoost, Transformers |
| Databases | PostgreSQL, InfluxDB, MongoDB |
| Cache/Queue | Redis, Celery |

## Quick Start

### Prerequisites

- Python 3.10+
- Conda (推荐) 或 Python venv
- Docker & Docker Compose (可选)
- Node.js 18+ (for frontend)
- PostgreSQL 15+ (数据库)
- Redis 7+ (缓存和任务队列)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/arcticquant/arcticquant.git
cd arcticquant
```

2. Create conda environment:
```bash
conda create -n arcticquant python=3.10 -y
conda activate arcticquant
pip install -r requirements.txt
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your configuration (数据库、Redis、Tushare token等)
```

4. Start services:

**方式一：使用 Docker（推荐）**
```bash
./docker-start.sh start
```

**方式二：本地运行**
```bash
# 启动后端
./start_backend.sh

# 启动前端（新终端）
./start_frontend.sh

# 启动 Celery（数据同步）
./scripts/start_celery.sh
```

5. Access the application:
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Frontend: http://172.16.10.3:3000 (或 http://localhost:3000)
- Flower (Celery monitor): http://localhost:5555

### 数据同步

系统已实现自动数据同步功能，支持从 Tushare/AKShare 获取A股数据：

1. **自动同步**（需要启动 Celery）:
```bash
# 启动 Celery Worker 和 Beat
./scripts/start_celery.sh
```

2. **手动同步**:
```bash
# 测试数据同步
python scripts/test_data_sync.py

# 全量数据抓取
python scripts/fetch_data.py --mode full
```

详细说明请参考 [数据同步指南](docs/data-sync-guide.md)

## Project Structure

```
ArcticQuant/
├── backend/
│   ├── app/           # FastAPI application
│   ├── ai/            # AI models and agents
│   ├── data/          # Data fetchers and processors
│   ├── trading/       # Trading engine
│   └── tasks/         # Celery tasks
├── frontend/          # React frontend
├── configs/           # Configuration files
├── scripts/           # Utility scripts
├── tests/             # Test suites
└── docker/            # Docker configurations
```

## Configuration

Key configuration files:
- `.env` - Environment variables
- `configs/settings.yaml` - Application settings
- `configs/factors.yaml` - Factor definitions

## License

MIT License
