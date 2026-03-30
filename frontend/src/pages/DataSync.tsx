import React, { useEffect, useState } from 'react';
import { dataSyncService, SyncStatus, Alert } from '../services/dataSyncService';
import { Button } from '../components/common/Button';
import './DataSync.css';

const DataSync: React.FC = () => {
  const [syncStatus, setSyncStatus] = useState<SyncStatus | null>(null);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [triggering, setTriggering] = useState<string | null>(null);
  const [autoRefresh, setAutoRefresh] = useState(true);

  // 获取同步状态
  const fetchSyncStatus = async () => {
    try {
      const status = await dataSyncService.getSyncStatus();
      setSyncStatus(status);
    } catch (error) {
      console.error('获取同步状态失败:', error);
    }
  };

  // 获取告警列表
  const fetchAlerts = async () => {
    try {
      const alertList = await dataSyncService.getAlerts({ limit: 50 });
      setAlerts(alertList);
    } catch (error) {
      console.error('获取告警列表失败:', error);
    }
  };

  // 刷新数据
  const refreshData = async () => {
    setRefreshing(true);
    await Promise.all([fetchSyncStatus(), fetchAlerts()]);
    setRefreshing(false);
  };

  // 触发同步
  const handleTriggerSync = async (syncType: 'full' | 'daily' | 'realtime') => {
    setTriggering(syncType);
    try {
      const result = await dataSyncService.triggerSync(syncType);
      alert(`同步任务已触发: ${result.message}`);
      // 等待2秒后刷新状态
      setTimeout(() => {
        refreshData();
      }, 2000);
    } catch (error: any) {
      alert(`触发同步失败: ${error.message || '未知错误'}`);
    } finally {
      setTriggering(null);
    }
  };

  // 初始化加载
  useEffect(() => {
    const loadData = async () => {
      setLoading(true);
      await refreshData();
      setLoading(false);
    };
    loadData();
  }, []);

  // 自动刷新
  useEffect(() => {
    if (!autoRefresh) return;

    const interval = setInterval(() => {
      refreshData();
    }, 30000); // 每30秒刷新一次

    return () => clearInterval(interval);
  }, [autoRefresh]);

  // 获取健康状态颜色
  const getHealthColor = (health: string) => {
    switch (health) {
      case 'healthy':
        return '#10b981'; // green
      case 'warning':
        return '#f59e0b'; // yellow
      case 'error':
        return '#ef4444'; // red
      default:
        return '#6b7280'; // gray
    }
  };

  // 获取告警级别颜色
  const getAlertLevelColor = (level: string) => {
    switch (level) {
      case 'CRITICAL':
        return '#dc2626'; // red-600
      case 'ERROR':
        return '#ef4444'; // red-500
      case 'WARNING':
        return '#f59e0b'; // yellow-500
      case 'INFO':
        return '#3b82f6'; // blue-500
      default:
        return '#6b7280'; // gray
    }
  };

  // 格式化时间
  const formatTime = (timeStr: string | null) => {
    if (!timeStr) return '未知';
    try {
      const date = new Date(timeStr);
      return date.toLocaleString('zh-CN');
    } catch {
      return timeStr;
    }
  };

  if (loading) {
    return (
      <div className="data-sync-container">
        <div className="loading">加载中...</div>
      </div>
    );
  }

  return (
    <div className="data-sync-container">
      <div className="data-sync-header">
        <h1>数据同步监控</h1>
        <div className="header-actions">
          <label className="auto-refresh-toggle">
            <input
              type="checkbox"
              checked={autoRefresh}
              onChange={(e) => setAutoRefresh(e.target.checked)}
            />
            <span>自动刷新 (30秒)</span>
          </label>
          <Button
            onClick={refreshData}
            disabled={refreshing}
            variant="secondary"
          >
            {refreshing ? '刷新中...' : '刷新'}
          </Button>
        </div>
      </div>

      {/* 同步状态卡片 */}
      <div className="status-cards">
        <div className="status-card">
          <div className="card-header">
            <h2>同步状态</h2>
            <div
              className="health-indicator"
              style={{ backgroundColor: getHealthColor(syncStatus?.sync_health || 'unknown') }}
            >
              {syncStatus?.sync_health === 'healthy' ? '正常' :
               syncStatus?.sync_health === 'warning' ? '警告' :
               syncStatus?.sync_health === 'error' ? '错误' : '未知'}
            </div>
          </div>
          <div className="status-info">
            <div className="info-item">
              <span className="info-label">最后同步时间:</span>
              <span className="info-value">{formatTime(syncStatus?.last_sync_time || null)}</span>
            </div>
            <div className="info-item">
              <span className="info-label">股票总数:</span>
              <span className="info-value">{syncStatus?.total_stocks || 0}</span>
            </div>
            <div className="info-item">
              <span className="info-label">最新K线日期:</span>
              <span className="info-value">{syncStatus?.latest_kline_date || '未知'}</span>
            </div>
            {syncStatus?.issues && syncStatus.issues.length > 0 && (
              <div className="issues-section">
                <h3>问题列表:</h3>
                <ul className="issues-list">
                  {syncStatus.issues.map((issue, index) => (
                    <li key={index} className={`issue-item issue-${(issue.severity || issue.level || 'info').toLowerCase()}`}>
                      <span className="issue-type">{issue.type}</span>
                      <span className="issue-message">{issue.message}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>

        {/* 手动触发同步 */}
        <div className="status-card">
          <div className="card-header">
            <h2>手动触发同步</h2>
          </div>
          <div className="trigger-buttons">
            <Button
              onClick={() => handleTriggerSync('full')}
              disabled={triggering !== null}
              variant="primary"
            >
              {triggering === 'full' ? '触发中...' : '全量同步'}
            </Button>
            <Button
              onClick={() => handleTriggerSync('daily')}
              disabled={triggering !== null}
              variant="primary"
            >
              {triggering === 'daily' ? '触发中...' : '每日同步'}
            </Button>
            <Button
              onClick={() => handleTriggerSync('realtime')}
              disabled={triggering !== null}
              variant="primary"
            >
              {triggering === 'realtime' ? '触发中...' : '实时行情'}
            </Button>
          </div>
          <div className="trigger-hint">
            <p>• 全量同步: 同步所有股票的基础信息和K线数据</p>
            <p>• 每日同步: 同步当日的K线数据</p>
            <p>• 实时行情: 同步当前实时行情数据</p>
          </div>
        </div>
      </div>

      {/* 告警列表 */}
      <div className="alerts-section">
        <div className="section-header">
          <h2>告警列表</h2>
          <span className="alert-count">共 {alerts.length} 条</span>
        </div>
        {alerts.length === 0 ? (
          <div className="no-alerts">暂无告警</div>
        ) : (
          <div className="alerts-list">
            {alerts.map((alert) => (
              <div key={alert.id} className="alert-item">
                <div className="alert-header">
                  <span
                    className="alert-level"
                    style={{ color: getAlertLevelColor(alert.level) }}
                  >
                    {alert.level}
                  </span>
                  <span className="alert-type">{alert.alert_type}</span>
                  <span className="alert-time">{formatTime(alert.timestamp)}</span>
                </div>
                <div className="alert-message">{alert.message}</div>
                {alert.details && Object.keys(alert.details).length > 0 && (
                  <div className="alert-details">
                    <pre>{JSON.stringify(alert.details, null, 2)}</pre>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default DataSync;
