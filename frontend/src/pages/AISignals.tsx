import React, { useState, useEffect, useCallback } from 'react';
import { Card } from '../components/common/Card';
import { Table } from '../components/common/Table';
import { SignalCard } from '../components/trading/SignalCard';
import { aiService } from '../services/aiService';
import type { AISignal, ModelsStatus } from '../types/ai';
import './AISignals.css';

const AISignals: React.FC = () => {
  const [signals, setSignals] = useState<AISignal[]>([]);
  const [modelsStatus, setModelsStatus] = useState<ModelsStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [selectedCode, setSelectedCode] = useState<string>('');

  const fetchSignals = useCallback(async () => {
    setLoading(true);
    try {
      const codes = ['600519.SH', '300750.SZ', '000001.SZ'];
      const result = await aiService.getBatchSignals(codes);
      setSignals(result);
    } catch (error) {
      console.error('Failed to fetch signals:', error);
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchModelsStatus = useCallback(async () => {
    try {
      const status = await aiService.getModelsStatus();
      setModelsStatus(status);
    } catch (error) {
      console.error('Failed to fetch models status:', error);
    }
  }, []);

  useEffect(() => {
    fetchSignals();
    fetchModelsStatus();
  }, [fetchSignals, fetchModelsStatus]);

  const handleGetSignal = async () => {
    if (!selectedCode) return;
    
    setLoading(true);
    try {
      const signal = await aiService.getSignal(selectedCode);
      setSignals((prev) => [signal, ...prev.filter((s) => s.code !== signal.code)]);
    } catch (error) {
      console.error('Failed to get signal:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="ai-signals">
      <div className="ai-signals__header">
        <h1 className="ai-signals__title">AI 信号分析</h1>
        <p className="ai-signals__subtitle">由多因子、趋势及情绪模型驱动的实时决策系统</p>
      </div>

      <div className="ai-signals__grid">
        <div className="ai-signals__main">
          <Card title="获取实时信号" className="ai-signals__search-card">
            <div className="ai-signals__search-box">
              <input
                type="text"
                value={selectedCode}
                onChange={(e) => setSelectedCode(e.target.value)}
                placeholder="输入股票代码 (如 600519.SH)"
                className="ai-signals__input"
              />
              <button
                onClick={handleGetSignal}
                disabled={loading || !selectedCode}
                className="ai-signals__button"
              >
                {loading ? '分析中...' : '获取信号'}
              </button>
            </div>
          </Card>

          <div className="ai-signals__list">
            {signals.map((signal) => (
              <SignalCard key={signal.code} signal={signal} />
            ))}
          </div>
        </div>

        <div className="ai-signals__sidebar">
          <Card title="模型状态" className="ai-signals__status-card">
            <div className="ai-signals__status-list">
              {modelsStatus && (
                <>
                  <div className="ai-signals__status-item">
                    <div className="ai-signals__status-info">
                      <span className="ai-signals__status-name">XGBoost 多因子</span>
                      <span className={`ai-signals__status-tag ${modelsStatus.xgboostFactor.status === 'ready' ? 'ai-signals__status-tag--ready' : ''}`}>
                        {modelsStatus.xgboostFactor.status}
                      </span>
                    </div>
                    <span className="ai-signals__status-version">v{modelsStatus.xgboostFactor.version}</span>
                  </div>
                  <div className="ai-signals__status-item">
                    <div className="ai-signals__status-info">
                      <span className="ai-signals__status-name">LSTM 趋势预测</span>
                      <span className={`ai-signals__status-tag ${modelsStatus.lstmTrend.status === 'ready' ? 'ai-signals__status-tag--ready' : ''}`}>
                        {modelsStatus.lstmTrend.status}
                      </span>
                    </div>
                    <span className="ai-signals__status-version">v{modelsStatus.lstmTrend.version}</span>
                  </div>
                  <div className="ai-signals__status-item">
                    <div className="ai-signals__status-info">
                      <span className="ai-signals__status-name">FinBERT 情绪分析</span>
                      <span className={`ai-signals__status-tag ${modelsStatus.finbertSentiment.status === 'ready' ? 'ai-signals__status-tag--ready' : ''}`}>
                        {modelsStatus.finbertSentiment.status}
                      </span>
                    </div>
                    <span className="ai-signals__status-version">v{modelsStatus.finbertSentiment.version}</span>
                  </div>
                </>
              )}
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default AISignals;
