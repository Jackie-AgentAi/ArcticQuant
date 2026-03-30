export interface StockInfo {
  code: string;
  name: string;
  market: 'SH' | 'SZ' | 'BJ';
  industry?: string;
  sector?: string;
  listDate?: string;
  status: 'ACTIVE' | 'SUSPENDED' | 'DELISTED';
  isSt: boolean;
  isHs300: boolean;
  isZz500: boolean;
}

export interface KlineData {
  code: string;
  tradeDate: string;
  open: number;
  high: number;
  low: number;
  close: number;
  preClose?: number;
  change?: number;
  pctChg?: number;
  volume: number;
  amount: number;
  turnoverRate?: number;
}

export interface FactorData {
  code: string;
  tradeDate: string;
  factorName: string;
  factorValue: number;
  factorRank?: number;
}

export interface StockQuote {
  code: string;
  name: string;
  price: number;
  change: number;
  pctChg: number;
  volume: number;
  amount: number;
  high: number;
  low: number;
  open: number;
  preClose: number;
  timestamp: string;
}
