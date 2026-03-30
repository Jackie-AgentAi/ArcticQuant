import React, { useState, useCallback } from 'react';
import { Card } from '../components/common/Card';
import { LineChart } from '../components/charts/LineChart';
import { tradingService } from '../services/tradingService';
import { Button } from '../components/common/Button';
import type { BacktestConfig, BacktestResult } from '../types/trading';
import './Backtest.css';

const Backtest: React.FC = () => {
  const [config, setConfig] = useState<BacktestConfig>({
    startDate: '2024-01-01',
    endDate: '2024-12-31',
    initialCapital: 1000000,
    strategyType: 'ai_consensus',
  });
  const [result, setResult] = useState<BacktestResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const runBacktest = useCallback(async () => {
    setLoading(true);
    setError(null);
    
    try {
      const backtestResult = await tradingService.runBacktest(config);
      setResult(backtestResult);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Backtest failed');
    } finally {
      setLoading(false);
    }
  }, [config]);

  const formatPercent = (value: number) => `${value >= 0 ? '+' : ''}${value.toFixed(2)}%`;
  const formatNumber = (value: number) => value.toLocaleString('zh-CN', { minimumFractionDigits: 2 });

  return (
    <div className="backtest">
      <div className="backtest__header">
        <h1 className="backtest__title">策略回测</h1>
        <p className="backtest__subtitle">验证您的交易逻辑在历史行情中的表现</p>
      </div>

      <div className="backtest__grid">
        <Card title="回测参数" className="backtest__config-card">
          <div className="backtest__form">
            <div className="backtest__form-group">
              <label className="backtest__label">开始日期</label>
              <input
                type="date"
                value={config.startDate}
                onChange={(e) => setConfig((c) => ({ ...c, startDate: e.target.value }))}
                className="backtest__input"
              />
            </div>
            <div className="backtest__form-group">
              <label className="backtest__label">结束日期</label>
              <input
                type="date"
                value={config.endDate}
                onChange={(e) => setConfig((c) => ({ ...c, endDate: e.target.value }))}
                className="backtest__input"
              />
            </div>
            <div className="backtest__form-group">
              <label className="backtest__label">初始资金 (¥)</label>
              <input
                type="number"
                value={config.initialCapital}
                onChange={(e) => setConfig((c) => ({ ...c, initialCapital: Number(e.target.value) }))}
                className="backtest__input"
              />
            </div>
            <div className="backtest__form-group">
              <label className="backtest__label">策略算法</label>
              <select
                value={config.strategyType}
                onChange={(e) => setConfig((c) => ({ ...c, strategyType: e.target.value }))}
                className="backtest__select"
              >
                <option value="ai_consensus">AI 综合共识</option>
                <option value="momentum">动量捕捉</option>
                <option value="value">价值回归</option>
              </select>
            </div>
            <div className="backtest__actions">
              <Button
                variant="primary"
                size="large"
                onClick={runBacktest}
                disabled={loading}
                className="backtest__run-btn"
              >
                {loading ? '正在计算...' : '开始回测'}
              </Button>
            </div>
            {error && <p className="backtest__error">{error}</p>}
          </div>
        </Card>

        {result && (
          <div className="backtest__results">
            <Card title="绩效分析" className="backtest__metrics-card">
              <div className="backtest__metrics-grid">
                <div className="backtest__metric">
                  <span className="backtest__metric-label">总收益率</span>
                  <span className={`backtest__metric-value ${result.totalReturn >= 0 ? 'arctic-text--positive' : 'arctic-text--negative'}`}>
                    {formatPercent(result.totalReturn)}
                  </span>
                </div>
                <div className="backtest__metric">
                  <span className="backtest__metric-label">年化收益</span>
                  <span className={`backtest__metric-value ${result.annualReturn >= 0 ? 'arctic-text--positive' : 'arctic-text--negative'}`}>
                    {formatPercent(result.annualReturn)}
                  </span>
                </div>
                <div className="backtest__metric">
                  <span className="backtest__metric-label">夏普比率</span>
                  <span className="backtest__metric-value">{result.sharpeRatio.toFixed(2)}</span>
                </div>
                <div className="backtest__metric">
                  <span className="backtest__metric-label">最大回撤</span>
                  <span className="backtest__metric-value arctic-text--negative">{formatPercent(-result.maxDrawdown)}</span>
                </div>
                <div className="backtest__metric">
                  <span className="backtest__metric-label">波动率</span>
                  <span className="backtest__metric-value">{formatPercent(result.volatility)}</span>
                </div>
                <div className="backtest__metric">
                  <span className="backtest__metric-label">最终净值</span>
                  <span className="backtest__metric-value">{result.finalNav.toFixed(4)}</span>
                </div>
                <div className="backtest__metric">
                  <span className="backtest__metric-label">交易次数</span>
                  <span className="backtest__metric-value">{result.totalTrades}</span>
                </div>
                <div className="backtest__metric">
                  <span className="backtest__metric-label">期末资产</span>
                  <span className="backtest__metric-value">¥{formatNumber(result.finalNav * config.initialCapital)}</span>
                </div>
              </div>
            </Card>

            <Card title="收益曲线" className="backtest__chart-card">
              <div className="backtest__chart-container">
                <LineChart
                  data={result.dailyRecords.map((r) => ({
                    time: r.date,
                    value: r.nav,
                  }))}
                  height={320}
                  color="#0071e3"
                  showArea
                />
              </div>
            </Card>
          </div>
        )}
      </div>
    </div>
  );
};

export default Backtest;
