import React, { useState } from 'react';
import { Card } from '../components/common/Card';
import { Button } from '../components/common/Button';
import './Settings.css';

interface RiskSettings {
  maxPositionRatio: number;
  singleStockMax: number;
  sectorMax: number;
  takeProfit: number;
  stopLoss: number;
  trailingStop: number;
  dailyLossLimit: number;
  maxTradesPerDay: number;
}

interface DataSettings {
  primarySource: 'tushare' | 'akshare';
  autoUpdate: boolean;
  updateTime: string;
}

const Settings: React.FC = () => {
  const [riskSettings, setRiskSettings] = useState<RiskSettings>({
    maxPositionRatio: 0.8,
    singleStockMax: 0.1,
    sectorMax: 0.3,
    takeProfit: 0.15,
    stopLoss: 0.08,
    trailingStop: 0.05,
    dailyLossLimit: 0.03,
    maxTradesPerDay: 20,
  });

  const [dataSettings, setDataSettings] = useState<DataSettings>({
    primarySource: 'tushare',
    autoUpdate: true,
    updateTime: '18:00',
  });

  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  const handleSaveRisk = async () => {
    setSaving(true);
    try {
      await new Promise((resolve) => setTimeout(resolve, 500));
      setMessage({ type: 'success', text: '风控设置已保存' });
      setTimeout(() => setMessage(null), 3000);
    } catch {
      setMessage({ type: 'error', text: '保存失败' });
    } finally {
      setSaving(false);
    }
  };

  const handleSaveData = async () => {
    setSaving(true);
    try {
      await new Promise((resolve) => setTimeout(resolve, 500));
      setMessage({ type: 'success', text: '数据设置已保存' });
      setTimeout(() => setMessage(null), 3000);
    } catch {
      setMessage({ type: 'error', text: '保存失败' });
    } finally {
      setSaving(false);
    }
  };

  const formatPercent = (value: number) => (value * 100).toFixed(0);
  const parsePercent = (value: string) => Number(value) / 100;

  return (
    <div className="settings-page">
      <div className="settings-page__header">
        <h1 className="settings-page__title">系统设置</h1>
        <p className="settings-page__subtitle">管理交易参数、数据源及个性化选项</p>
      </div>

      {message && (
        <div className={`settings-page__message settings-page__message--${message.type}`}>
          {message.text}
        </div>
      )}

      <div className="settings-page__grid">
        <Card title="风险控制" subtitle="设置自动交易的边界条件" className="settings-page__card">
          <div className="settings-page__form">
            <div className="settings-page__form-grid">
              <div className="settings-page__field">
                <label className="settings-page__label">最大总仓位 (%)</label>
                <input
                  type="number"
                  value={formatPercent(riskSettings.maxPositionRatio)}
                  onChange={(e) => setRiskSettings((s) => ({ ...s, maxPositionRatio: parsePercent(e.target.value) }))}
                  className="settings-page__input"
                />
              </div>
              <div className="settings-page__field">
                <label className="settings-page__label">单票最大仓位 (%)</label>
                <input
                  type="number"
                  value={formatPercent(riskSettings.singleStockMax)}
                  onChange={(e) => setRiskSettings((s) => ({ ...s, singleStockMax: parsePercent(e.target.value) }))}
                  className="settings-page__input"
                />
              </div>
              <div className="settings-page__field">
                <label className="settings-page__label">行业最大仓位 (%)</label>
                <input
                  type="number"
                  value={formatPercent(riskSettings.sectorMax)}
                  onChange={(e) => setRiskSettings((s) => ({ ...s, sectorMax: parsePercent(e.target.value) }))}
                  className="settings-page__input"
                />
              </div>
              <div className="settings-page__field">
                <label className="settings-page__label">每日最大交易次数</label>
                <input
                  type="number"
                  value={riskSettings.maxTradesPerDay}
                  onChange={(e) => setRiskSettings((s) => ({ ...s, maxTradesPerDay: Number(e.target.value) }))}
                  className="settings-page__input"
                />
              </div>
              <div className="settings-page__field">
                <label className="settings-page__label">止盈比例 (%)</label>
                <input
                  type="number"
                  value={formatPercent(riskSettings.takeProfit)}
                  onChange={(e) => setRiskSettings((s) => ({ ...s, takeProfit: parsePercent(e.target.value) }))}
                  className="settings-page__input"
                />
              </div>
              <div className="settings-page__field">
                <label className="settings-page__label">止损比例 (%)</label>
                <input
                  type="number"
                  value={formatPercent(riskSettings.stopLoss)}
                  onChange={(e) => setRiskSettings((s) => ({ ...s, stopLoss: parsePercent(e.target.value) }))}
                  className="settings-page__input"
                />
              </div>
              <div className="settings-page__field">
                <label className="settings-page__label">移动止损 (%)</label>
                <input
                  type="number"
                  value={formatPercent(riskSettings.trailingStop)}
                  onChange={(e) => setRiskSettings((s) => ({ ...s, trailingStop: parsePercent(e.target.value) }))}
                  className="settings-page__input"
                />
              </div>
              <div className="settings-page__field">
                <label className="settings-page__label">日亏损限制 (%)</label>
                <input
                  type="number"
                  value={formatPercent(riskSettings.dailyLossLimit)}
                  onChange={(e) => setRiskSettings((s) => ({ ...s, dailyLossLimit: parsePercent(e.target.value) }))}
                  className="settings-page__input"
                />
              </div>
            </div>
            <div className="settings-page__actions">
              <Button variant="primary" onClick={handleSaveRisk} disabled={saving}>
                {saving ? '正在保存...' : '保存风控设置'}
              </Button>
            </div>
          </div>
        </Card>

        <Card title="数据源设置" subtitle="配置行情和因子数据的来源" className="settings-page__card">
          <div className="settings-page__form">
            <div className="settings-page__form-grid">
              <div className="settings-page__field">
                <label className="settings-page__label">主数据源</label>
                <select
                  value={dataSettings.primarySource}
                  onChange={(e) => setDataSettings((s) => ({ ...s, primarySource: e.target.value as 'tushare' | 'akshare' }))}
                  className="settings-page__select"
                >
                  <option value="tushare">Tushare Pro API</option>
                  <option value="akshare">AKShare (Open Source)</option>
                </select>
              </div>
              <div className="settings-page__field">
                <label className="settings-page__label">自动更新</label>
                <select
                  value={dataSettings.autoUpdate ? 'yes' : 'no'}
                  onChange={(e) => setDataSettings((s) => ({ ...s, autoUpdate: e.target.value === 'yes' }))}
                  className="settings-page__select"
                >
                  <option value="yes">开启自动更新</option>
                  <option value="no">关闭自动更新</option>
                </select>
              </div>
              <div className="settings-page__field">
                <label className="settings-page__label">更新时间</label>
                <input
                  type="time"
                  value={dataSettings.updateTime}
                  onChange={(e) => setDataSettings((s) => ({ ...s, updateTime: e.target.value }))}
                  className="settings-page__input"
                />
              </div>
            </div>
            <div className="settings-page__actions">
              <Button variant="primary" onClick={handleSaveData} disabled={saving}>
                {saving ? '正在保存...' : '保存数据设置'}
              </Button>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
};

export default Settings;
