export type OrderDirection = 'BUY' | 'SELL';
export type OrderStatus = 'PENDING' | 'SUBMITTED' | 'PARTIAL' | 'FILLED' | 'CANCELLED' | 'REJECTED';
export type OrderType = 'LIMIT' | 'MARKET';

export interface Order {
  orderId: string;
  code: string;
  direction: OrderDirection;
  price: number;
  volume: number;
  orderType: OrderType;
  status: OrderStatus;
  filledPrice: number;
  filledVolume: number;
  commission: number;
  createdAt: string;
}

export interface Position {
  code: string;
  name?: string;
  volume: number;
  availableVolume: number;
  costPrice: number;
  currentPrice: number;
  marketValue: number;
  profitLoss: number;
  profitPct: number;
}

export interface Account {
  totalAsset: number;
  availableCash: number;
  frozenCash: number;
  marketValue: number;
  totalProfit: number;
  todayProfit: number;
  positionsCount: number;
}

export interface Trade {
  tradeId: string;
  orderId: string;
  code: string;
  direction: OrderDirection;
  price: number;
  volume: number;
  amount: number;
  commission: number;
  tradeTime: string;
}

export interface BacktestConfig {
  startDate: string;
  endDate: string;
  initialCapital: number;
  strategyType: string;
  commissionRate?: number;
  slippage?: number;
}

export interface BacktestResult {
  totalReturn: number;
  annualReturn: number;
  volatility: number;
  sharpeRatio: number;
  maxDrawdown: number;
  finalNav: number;
  totalTrades: number;
  dailyRecords: Array<{
    date: string;
    nav: number;
    totalAsset: number;
    positions: number;
  }>;
}
