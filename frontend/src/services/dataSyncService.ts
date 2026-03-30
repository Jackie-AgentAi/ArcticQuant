import { api } from './api';

export interface SyncStatus {
  last_sync_time: string | null;
  total_stocks: number;
  latest_kline_date: string | null;
  sync_health: 'healthy' | 'warning' | 'error';
  issues: Array<{
    type: string;
    message: string;
    severity?: string;
    level?: string;
  }>;
}

export interface Alert {
  id: string;
  alert_type: string;
  level: 'INFO' | 'WARNING' | 'ERROR' | 'CRITICAL';
  message: string;
  details?: Record<string, any>;
  timestamp: string;
}

export interface ValidationResult {
  total: number;
  matched: number;
  mismatched: number;
  tolerance: number;
  results: Array<{
    code: string;
    match: boolean;
    differences?: Record<string, any>;
  }>;
}

class DataSyncService {
  /**
   * 获取同步状态
   */
  async getSyncStatus(): Promise<SyncStatus> {
    return api.get<SyncStatus>('/admin/sync-status');
  }

  /**
   * 获取告警列表
   */
  async getAlerts(params?: {
    alert_type?: string;
    level?: string;
    limit?: number;
  }): Promise<Alert[]> {
    return api.get<Alert[]>('/admin/alerts', { params });
  }

  /**
   * 手动触发同步
   */
  async triggerSync(syncType: 'full' | 'daily' | 'realtime', codes?: string[]): Promise<{
    status: string;
    message: string;
    task_id?: string;
  }> {
    const params: Record<string, any> = { sync_type: syncType };
    if (codes && codes.length > 0) {
      params.codes = codes;
    }
    return api.post('/admin/sync/trigger', null, { params });
  }

  /**
   * 数据验证
   */
  async validateData(codes: string[], tradeDate?: string): Promise<ValidationResult> {
    const params: Record<string, any> = {};
    codes.forEach((code, index) => {
      params[`codes`] = codes;
    });
    if (tradeDate) {
      params.trade_date = tradeDate;
    }
    return api.post<ValidationResult>('/admin/validate', null, { params });
  }

  /**
   * 数据质量检查
   */
  async checkDataQuality(code: string, tradeDate?: string): Promise<{
    quality_level: 'EXCELLENT' | 'GOOD' | 'WARNING' | 'ERROR';
    total_issues: number;
    issues: Array<{
      type: string;
      message: string;
      severity: string;
    }>;
  }> {
    const params: Record<string, any> = {};
    if (tradeDate) {
      params.trade_date = tradeDate;
    }
    return api.get(`/admin/quality-check/${code}`, { params });
  }
}

export const dataSyncService = new DataSyncService();
