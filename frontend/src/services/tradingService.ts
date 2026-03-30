import { api } from './api';

export interface Order {
  order_id: string;
  code: string;
  direction: string;
  price: number;
  volume: number;
  filled_price: number;
  filled_volume: number;
  status: string;
  created_at: string;
}

export interface Position {
  code: string;
  volume: number;
  cost_price: number;
  market_value: number;
  profit_loss: number;
  profit_pct: number;
}

export interface Account {
  total_asset: number;
  available_cash: number;
  market_value: number;
  total_profit: number;
  positions_count: number;
}

export interface Trade {
  trade_id: string;
  code: string;
  direction: string;
  price: number;
  volume: number;
  timestamp: string;
}

class TradingService {
  async submitOrder(data: {
    code: string;
    direction: string;
    price: number;
    volume: number;
    order_type?: string;
  }): Promise<Order> {
    return api.post('/trading/order', data);
  }

  async cancelOrder(orderId: string): Promise<{ status: string }> {
    return api.delete(`/trading/order/${orderId}`);
  }

  async getOrders(params?: { status?: string }): Promise<Order[]> {
    return api.get('/trading/orders', { params });
  }

  async getPositions(): Promise<Position[]> {
    return api.get('/trading/positions');
  }

  async getAccount(): Promise<Account> {
    return api.get('/trading/account');
  }

  async getTrades(params?: { limit?: number }): Promise<{ trades: Trade[]; total: number }> {
    return api.get('/trading/trades', { params });
  }

  async runMarketScan(marketData: Record<string, number>): Promise<{ status: string }> {
    return api.post('/trading/market/scan', marketData);
  }
}

export const tradingService = new TradingService();
