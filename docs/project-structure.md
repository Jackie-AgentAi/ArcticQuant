# ArcticQuant 项目目录结构

> **更新日期**: 2026-01-14

```
ArcticQuant/
├── 📁 docs/                           # 项目文档
│   ├── requirements-analysis.md       # 需求分析文档
│   ├── project-structure.md           # 项目结构说明
│   ├── api-design.md                  # API设计文档
│   ├── database-schema.md             # 数据库设计
│   └── deployment-guide.md            # 部署指南
│
├── 📁 backend/                        # 后端服务 (Python)
│   ├── 📁 skills/                     # ⭐ Skills框架 (技能管理核心)
│   │   ├── __init__.py                # 框架入口
│   │   ├── skills.md                  # 📋 技能管理文档(统一调配)
│   │   ├── base.py                    # 技能基类定义
│   │   ├── registry.py                # 技能注册中心
│   │   ├── dispatcher.py              # 技能调度器
│   │   ├── config.py                  # 技能配置管理
│   │   │
│   │   ├── 📁 data/                   # 数据技能
│   │   │   ├── __init__.py
│   │   │   ├── stock_fetcher.py       # 股票数据采集
│   │   │   ├── factor_calculator.py   # 因子计算器
│   │   │   ├── news_collector.py      # 新闻采集器
│   │   │   └── data_cleaner.py        # 数据清洗器
│   │   │
│   │   ├── 📁 ai/                     # AI技能
│   │   │   ├── __init__.py
│   │   │   ├── factor_agent.py        # 多因子选股Agent
│   │   │   ├── lstm_agent.py          # LSTM趋势Agent
│   │   │   ├── sentiment_agent.py     # 情绪分析Agent
│   │   │   └── consensus_engine.py    # 共识决策引擎
│   │   │
│   │   ├── 📁 trading/                # 交易技能
│   │   │   ├── __init__.py
│   │   │   ├── backtester.py          # 回测引擎
│   │   │   ├── paper_executor.py      # 模拟交易
│   │   │   └── order_manager.py       # 订单管理
│   │   │
│   │   ├── 📁 analysis/               # 分析技能
│   │   │   ├── __init__.py
│   │   │   ├── factor_analyzer.py     # 因子分析
│   │   │   └── performance_analyzer.py # 绩效分析
│   │   │
│   │   └── 📁 visualization/          # 可视化技能
│   │       ├── __init__.py
│   │       ├── chart_generator.py     # 图表生成
│   │       └── report_generator.py    # 报告生成
│   │
│   ├── 📁 app/
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI 入口
│   │   ├── config.py                  # 配置管理
│   │   │
│   │   ├── 📁 api/                    # API路由
│   │   │   ├── __init__.py
│   │   │   ├── v1/
│   │   │   │   ├── auth.py            # 认证接口
│   │   │   │   ├── stocks.py          # 股票数据接口
│   │   │   │   ├── factors.py         # 因子数据接口
│   │   │   │   ├── signals.py         # AI信号接口
│   │   │   │   ├── trades.py          # 交易接口
│   │   │   │   └── backtest.py        # 回测接口
│   │   │   └── websocket/
│   │   │       ├── quotes.py          # 实时行情推送
│   │   │       └── signals.py         # 实时信号推送
│   │   │
│   │   ├── 📁 models/                 # 数据模型
│   │   │   ├── __init__.py
│   │   │   ├── stock.py               # 股票模型
│   │   │   ├── factor.py              # 因子模型
│   │   │   ├── signal.py              # 信号模型
│   │   │   ├── trade.py               # 交易模型
│   │   │   └── user.py                # 用户模型
│   │   │
│   │   ├── 📁 services/               # 业务服务
│   │   │   ├── __init__.py
│   │   │   ├── data_service.py        # 数据服务
│   │   │   ├── factor_service.py      # 因子计算服务
│   │   │   ├── trading_service.py     # 交易服务
│   │   │   ├── backtest_service.py    # 回测服务
│   │   │   └── risk_service.py        # 风控服务
│   │   │
│   │   └── 📁 core/                   # 核心模块
│   │       ├── __init__.py
│   │       ├── database.py            # 数据库连接
│   │       ├── cache.py               # 缓存管理
│   │       ├── security.py            # 安全认证
│   │       └── exceptions.py          # 异常处理
│   │
│   ├── 📁 ai/                         # AI模型引擎
│   │   ├── __init__.py
│   │   │
│   │   ├── 📁 agents/                 # AI Agent 集群
│   │   │   ├── __init__.py
│   │   │   ├── base_agent.py          # Agent基类
│   │   │   ├── factor_agent.py        # 因子选股Agent
│   │   │   ├── lstm_agent.py          # LSTM趋势Agent
│   │   │   ├── sentiment_agent.py     # 情绪分析Agent
│   │   │   ├── risk_agent.py          # 风险管理Agent
│   │   │   ├── execution_agent.py     # 执行Agent
│   │   │   └── consensus_engine.py    # 共识决策引擎
│   │   │
│   │   ├── 📁 models/                 # AI模型
│   │   │   ├── __init__.py
│   │   │   ├── 📁 xgboost/            # XGBoost多因子模型
│   │   │   │   ├── __init__.py
│   │   │   │   ├── factor_model.py
│   │   │   │   ├── trainer.py
│   │   │   │   └── predictor.py
│   │   │   │
│   │   │   ├── 📁 lstm/               # LSTM趋势模型
│   │   │   │   ├── __init__.py
│   │   │   │   ├── model.py           # 模型定义
│   │   │   │   ├── trainer.py         # 训练器
│   │   │   │   ├── predictor.py       # 预测器
│   │   │   │   └── dataset.py         # 数据集处理
│   │   │   │
│   │   │   └── 📁 sentiment/          # 情绪分析模型
│   │   │       ├── __init__.py
│   │   │       ├── finbert.py         # FinBERT情绪模型
│   │   │       ├── news_analyzer.py   # 新闻分析器
│   │   │       └── event_extractor.py # 事件抽取器
│   │   │
│   │   └── 📁 utils/                  # AI工具
│   │       ├── __init__.py
│   │       ├── feature_engineer.py    # 特征工程
│   │       ├── model_utils.py         # 模型工具
│   │       └── evaluation.py          # 评估指标
│   │
│   ├── 📁 data/                       # 数据处理
│   │   ├── __init__.py
│   │   │
│   │   ├── 📁 collectors/             # 数据采集器
│   │   │   ├── __init__.py
│   │   │   ├── tushare_collector.py   # Tushare数据采集
│   │   │   ├── akshare_collector.py   # AKShare数据采集
│   │   │   ├── news_collector.py      # 新闻采集
│   │   │   └── realtime_collector.py  # 实时数据采集
│   │   │
│   │   ├── 📁 processors/             # 数据处理器
│   │   │   ├── __init__.py
│   │   │   ├── kline_processor.py     # K线数据处理
│   │   │   ├── factor_calculator.py   # 因子计算
│   │   │   └── data_cleaner.py        # 数据清洗
│   │   │
│   │   └── 📁 factors/                # 因子库
│   │       ├── __init__.py
│   │       ├── value_factors.py       # 价值因子
│   │       ├── growth_factors.py      # 成长因子
│   │       ├── quality_factors.py     # 质量因子
│   │       ├── momentum_factors.py    # 动量因子
│   │       ├── volatility_factors.py  # 波动因子
│   │       └── technical_factors.py   # 技术因子
│   │
│   ├── 📁 trading/                    # 交易系统
│   │   ├── __init__.py
│   │   │
│   │   ├── 📁 engine/                 # 交易引擎
│   │   │   ├── __init__.py
│   │   │   ├── strategy_engine.py     # 策略引擎
│   │   │   ├── order_engine.py        # 订单引擎
│   │   │   └── risk_engine.py         # 风控引擎
│   │   │
│   │   ├── 📁 brokers/                # 券商接口
│   │   │   ├── __init__.py
│   │   │   ├── base_broker.py         # 基类
│   │   │   ├── paper_broker.py        # 模拟交易
│   │   │   ├── qmt_broker.py          # MiniQMT接口
│   │   │   └── xtp_broker.py          # XTP接口
│   │   │
│   │   └── 📁 backtest/               # 回测引擎
│   │       ├── __init__.py
│   │       ├── backtest_engine.py     # 回测引擎
│   │       ├── performance.py         # 绩效分析
│   │       └── optimizer.py           # 参数优化
│   │
│   ├── 📁 tasks/                      # 异步任务
│   │   ├── __init__.py
│   │   ├── celery_app.py              # Celery配置
│   │   ├── data_tasks.py              # 数据任务
│   │   ├── model_tasks.py             # 模型任务
│   │   └── trading_tasks.py           # 交易任务
│   │
│   ├── 📁 tests/                      # 测试
│   │   ├── __init__.py
│   │   ├── test_api/
│   │   ├── test_ai/
│   │   ├── test_trading/
│   │   └── conftest.py
│   │
│   ├── requirements.txt               # Python依赖
│   ├── requirements-dev.txt           # 开发依赖
│   ├── Dockerfile                     # Docker配置
│   └── pyproject.toml                 # 项目配置
│
├── 📁 frontend/                       # 前端应用 (React)
│   ├── 📁 src/
│   │   ├── 📁 components/             # 通用组件
│   │   │   ├── charts/                # 图表组件
│   │   │   │   ├── KlineChart.tsx     # K线图
│   │   │   │   ├── LineChart.tsx      # 折线图
│   │   │   │   └── HeatMap.tsx        # 热力图
│   │   │   ├── layout/                # 布局组件
│   │   │   ├── forms/                 # 表单组件
│   │   │   └── common/                # 通用组件
│   │   │
│   │   ├── 📁 features/               # 功能模块
│   │   │   ├── dashboard/             # 仪表盘
│   │   │   ├── trading/               # 交易
│   │   │   ├── quotes/                # 看盘
│   │   │   ├── backtest/              # 回测
│   │   │   ├── portfolio/             # 持仓
│   │   │   ├── signals/               # AI信号
│   │   │   └── settings/              # 设置
│   │   │
│   │   ├── 📁 hooks/                  # 自定义Hooks
│   │   │   ├── useWebSocket.ts
│   │   │   ├── useQuotes.ts
│   │   │   └── useAuth.ts
│   │   │
│   │   ├── 📁 services/               # API服务
│   │   │   ├── api.ts                 # API客户端
│   │   │   ├── stockService.ts
│   │   │   ├── tradingService.ts
│   │   │   └── signalService.ts
│   │   │
│   │   ├── 📁 store/                  # 状态管理
│   │   │   ├── index.ts
│   │   │   ├── quotesSlice.ts
│   │   │   └── tradingSlice.ts
│   │   │
│   │   ├── 📁 styles/                 # 样式
│   │   │   ├── globals.css
│   │   │   ├── variables.css
│   │   │   └── components/
│   │   │
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── vite-env.d.ts
│   │
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   └── Dockerfile
│
├── 📁 desktop/                        # 桌面客户端 (Electron)
│   ├── 📁 main/                       # 主进程
│   ├── 📁 renderer/                   # 渲染进程
│   ├── package.json
│   └── electron.config.js
│
├── 📁 models/                         # 预训练模型存储
│   ├── xgboost/                       # XGBoost模型文件
│   ├── lstm/                          # LSTM模型文件
│   └── sentiment/                     # 情绪模型文件
│
├── 📁 data/                           # 数据存储
│   ├── raw/                           # 原始数据
│   ├── processed/                     # 处理后数据
│   ├── factors/                       # 因子数据
│   └── backtest/                      # 回测结果
│
├── 📁 notebooks/                      # Jupyter笔记本
│   ├── 01_data_exploration.ipynb      # 数据探索
│   ├── 02_factor_analysis.ipynb       # 因子分析
│   ├── 03_xgboost_training.ipynb      # XGBoost训练
│   ├── 04_lstm_training.ipynb         # LSTM训练
│   └── 05_sentiment_analysis.ipynb    # 情绪分析
│
├── 📁 scripts/                        # 工具脚本
│   ├── init_db.py                     # 初始化数据库
│   ├── sync_data.py                   # 数据同步
│   ├── train_models.py                # 模型训练
│   └── start_services.ps1             # 启动服务
│
├── 📁 configs/                        # 配置文件
│   ├── config.yaml                    # 主配置
│   ├── skills_config.yaml             # ⭐ 技能配置(Skills框架)
│   ├── factors.yaml                   # 因子配置
│   ├── risk_control.yaml              # 风控配置
│   └── logging.yaml                   # 日志配置
│
├── 📁 deployments/                    # 部署配置
│   ├── docker-compose.yml             # Docker编排
│   ├── docker-compose.dev.yml         # 开发环境
│   └── docker-compose.prod.yml        # 生产环境
│
├── .env.example                       # 环境变量模板
├── .gitignore                         # Git忽略
├── README.md                          # 项目说明
└── LICENSE                            # 许可证
```

## 核心模块说明

### 0. Skills Framework (技能框架) ⭐

Skills框架是项目的核心能力层，提供统一的技能管理机制：

**框架文件:**
- `skills.md`: 技能管理中心文档，统一调配所有技能
- `base.py`: 技能基类(BaseSkill)，定义标准接口
- `registry.py`: 技能注册中心，自动发现和管理技能
- `dispatcher.py`: 技能调度器，支持单执行、链式、并行调用
- `config.py`: 配置管理器，从YAML加载技能参数

**技能分类:**
| 分类 | 目录 | 说明 |
|-----|------|-----|
| DataSkills | `skills/data/` | 数据采集、处理、清洗 |
| AISkills | `skills/ai/` | AI分析、预测、决策 |
| TradingSkills | `skills/trading/` | 回测、交易执行 |
| AnalysisSkills | `skills/analysis/` | 因子分析、绩效分析 |
| VisualizationSkills | `skills/visualization/` | 图表、报告生成 |

**使用示例:**
```python
from backend.skills import skill_dispatcher, skill_registry

# 执行单个技能
result = await skill_dispatcher.execute(
    "data.stock_fetcher",
    codes=["600519"],
    start_date="2025-01-01"
)

# 链式调用
results = await skill_dispatcher.execute_chain([
    ("data.stock_fetcher", {"codes": ["600519"]}),
    ("ai.factor_agent", {"top_n": 10}),
])

# 并行执行
results = await skill_dispatcher.execute_parallel([
    ("ai.factor_agent", {"code": "600519"}),
    ("ai.lstm_agent", {"code": "600519"}),
])
```

### 1. Backend (后端服务)
- **skills/**: ⭐ Skills框架（技能管理核心）
- **app/**: FastAPI Web应用
- **ai/**: AI模型和Agent系统
- **data/**: 数据采集和处理
- **trading/**: 交易和回测引擎

### 2. Frontend (前端应用)
- 基于React + TypeScript + Vite
- 使用TradingView Lightweight Charts绘制K线
- WebSocket实时数据推送

### 3. Desktop (桌面客户端)
- 基于Electron构建跨平台客户端
- 支持更专业的看盘体验

### 4. AI模型
- **XGBoost**: 多因子选股模型
- **LSTM**: 股价趋势预测
- **FinBERT**: 情绪分析

### 5. 数据层
- PostgreSQL: 关系型数据
- InfluxDB: 时序行情数据
- MongoDB: 新闻文档数据
- Redis: 缓存和实时数据
