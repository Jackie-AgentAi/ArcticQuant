# Instructions

## ArcticQuant 开发指令文档

> 本文档记录了项目开发过程中的指令和进度

---

## 阶段总览

| 阶段 | 名称 | 状态 | 关键任务 |
|------|------|------|---------|
| Phase 1 | 基础设施搭建 | ✅ 已完成 | 项目结构、数据库、数据采集 |
| Phase 2 | AI模型开发 | 🔲 待开始 | XGBoost、LSTM、情绪分析、Agent |
| Phase 3 | 交易系统开发 | 🔲 待开始 | 回测引擎、模拟交易、风控 |
| Phase 4 | API完善与测试 | 🔲 待开始 | test.rest 测试文件 |
| Phase 5 | 数据初始化 | 🔲 待开始 | seed.sql 种子数据 |
| Phase 6 | 前端核心功能 | 🔲 待开始 | React Dashboard |
| Phase 7 | 扩展功能实现 | 🔲 待开始 | Apple风格UI优化 |
| Phase 8 | 测试与优化 | 🔲 待开始 | 单元测试、性能优化 |
| Phase 9 | 部署与交付 | 🔲 待开始 | Docker、CI/CD |

---

## 开发指令

### 1. 需求和设计文档 ✅
生成详细的需求和设计文档，放在 `0001-spec.md` 文件中。

### 2. 生成实现计划 ✅
按照 `0001-spec.md` 生成详细的实现计划，放在 `0002-implementation-plan.md` 文件中。

### 3. Phase 1: 基础设施搭建 ✅
- 项目目录结构
- Docker 环境配置
- 数据库模型设计
- 数据采集模块 (Tushare/AKShare)
- FastAPI 基础框架

### 4. Phase 2: AI模型开发
继续开发 Phase 2 全部功能：
- XGBoost 多因子选股模型
- LSTM 趋势分类器
- 情绪分析 (FinBERT)
- AI Agent 集群与共识引擎

### 5. Phase 3: 交易系统开发
继续开发 Phase 3 全部功能：
- 回测引擎
- 模拟交易
- 风险控制
- 券商接口适配

### 6. Phase 4: API完善与测试
撰写 `tests/test.rest` 测试文件，包含所有API端点测试。

### 7. Phase 5: 数据初始化
创建 `scripts/seed.sql` 种子数据文件，包含：
- 50只A股股票信息
- 交易日历数据
- 初始账户资金

### 8. Phase 6: 前端核心功能
React + TypeScript + Vite 前端开发：
- Dashboard 仪表盘
- K线图表组件
- 持仓管理
- AI信号展示

### 9. Phase 7: 扩展功能实现
按照 Apple 官网设计风格优化 UI/UX：
- 简约主义设计
- 微交互动效
- 响应式布局

### 10. Phase 8: 测试与优化
- 单元测试 (pytest, Jest)
- 集成测试
- 性能优化
- 代码覆盖率 >80%

### 11. Phase 9: 部署与交付
- Docker 生产环境配置
- CI/CD 流水线
- 监控告警
- 文档完善

---

## 开发工具配置

### Pre-commit & GitHub Actions
使用 pre-commit 初始化配置文件，搭建适用于 Python 和 TypeScript 的环境，同时配置 GitHub Action 工作流。

### Makefile
在根目录创建 Makefile，包含：
- `make dev` - 启动开发环境
- `make test` - 运行测试
- `make lint` - 代码检查
- `make docker-up` - 启动 Docker 服务

---

## 参考项目

- [Moon Dev AI Agents for Trading](https://github.com/YOUR_USERNAME/moon-dev-ai-agents-for-trading.git)
- Microsoft Qlib
- VeighNa (vnpy)