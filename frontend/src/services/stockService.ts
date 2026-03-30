import { api } from './api';

export interface Stock {
  code: string;
  name: string;
  market: string;
  industry: string;
  list_date: string;
  status: string;
}

export interface KlineData {
  code: string;
  trade_date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  amount: number;
}

export interface StockQuote {
  code: string;
  name: string;
  price: number;
  change: number;
  change_pct: number;
  volume: number;
  amount: number;
  turnover_rate: number;
}

class StockService {
  async getStockList(params?: {
    market?: string;
    industry?: string;
    status?: string;
    page?: number;
    page_size?: number;
  }): Promise<{ list: Stock[]; total: number }> {
    return api.get('/stocks/', { params });
  }

  async getStockInfo(code: string): Promise<Stock> {
    return api.get(`/stocks/${code}`);
  }

  async getKline(
    code: string,
    params?: {
      start_date?: string;
      end_date?: string;
      adj?: string;
    }
  ): Promise<KlineData[]> {
    return api.get(`/stocks/${code}/kline`, { params });
  }

  async getBatchKline(
    codes: string[],
    params?: {
      start_date?: string;
      end_date?: string;
    }
  ): Promise<KlineData[]> {
    return api.post('/stocks/kline/batch', { codes, ...params });
  }

  async getQuote(codes: string[]): Promise<StockQuote[]> {
    return api.post('/stocks/quote', { codes });
  }

  async searchStocks(keyword: string): Promise<Stock[]> {
    return api.get('/stocks/search', { params: { q: keyword } });
  }
}

export const stockService = new StockService();
