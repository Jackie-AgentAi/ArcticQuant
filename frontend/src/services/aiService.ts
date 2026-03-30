import { api } from './api';

export interface AISignal {
  code: string;
  final_score: number;
  final_recommendation: string;
  confidence: number;
  threshold_met: boolean;
  agents: {
    factor: { score: number; recommendation: string };
    lstm: { score: number; recommendation: string };
    sentiment: { score: number; recommendation: string };
  };
}

export interface ModelStatus {
  xgboost_factor: { status: string; version: string; last_update: string };
  lstm_trend: { status: string; version: string; last_update: string };
  finbert_sentiment: { status: string; version: string; last_update: string };
}

export interface BacktestResult {
  total_return: number;
  annual_return: number;
  volatility: number;
  sharpe_ratio: number;
  max_drawdown: number;
  final_nav: number;
  total_trades: number;
  daily_records: any[];
}

class AIService {
  async getSignal(code: string, includeNews?: boolean): Promise<AISignal> {
    return api.post('/ai/signal', { code, include_news: includeNews });
  }

  async getBatchSignals(codes: string[]): Promise<AISignal[]> {
    return api.post('/ai/signals/batch', { codes });
  }

  async getModelsStatus(): Promise<ModelStatus> {
    return api.get('/ai/models/status');
  }

  async retrainModels(): Promise<{ status: string; message: string }> {
    return api.post('/ai/models/retrain');
  }

  async runBacktest(data: {
    start_date: string;
    end_date: string;
    initial_capital?: number;
    strategy_type?: string;
  }): Promise<BacktestResult> {
    return api.post('/backtest/run', data);
  }

  async optimizeParameters(data: {
    start_date: string;
    end_date: string;
    param_grid: Record<string, number[]>;
    metric?: string;
  }): Promise<any> {
    return api.post('/backtest/optimize', data);
  }

  async getBacktestHistory(limit?: number): Promise<any> {
    return api.get('/backtest/history', { params: { limit } });
  }

  async getBacktestResult(backtestId: string): Promise<any> {
    return api.get(`/backtest/results/${backtestId}`);
  }
}

export const aiService = new AIService();
