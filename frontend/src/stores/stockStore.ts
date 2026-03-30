import { create } from 'zustand';
import { stockService, Stock, KlineData } from '../services/stockService';

interface StockState {
  stocks: Stock[];
  selectedStock: Stock | null;
  klineData: KlineData[];
  loading: boolean;
  error: string | null;
  
  fetchStocks: (params?: any) => Promise<void>;
  selectStock: (code: string) => Promise<void>;
  fetchKline: (code: string, params?: any) => Promise<void>;
  clearSelectedStock: () => void;
}

export const useStockStore = create<StockState>((set, get) => ({
  stocks: [],
  selectedStock: null,
  klineData: [],
  loading: false,
  error: null,

  fetchStocks: async (params) => {
    set({ loading: true, error: null });
    try {
      const result = await stockService.getStockList(params);
      set({ stocks: result.list, loading: false });
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  selectStock: async (code) => {
    set({ loading: true });
    try {
      const stock = await stockService.getStockInfo(code);
      set({ selectedStock: stock, loading: false });
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  fetchKline: async (code, params) => {
    set({ loading: true, error: null });
    try {
      const data = await stockService.getKline(code, params);
      set({ klineData: data, loading: false });
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  clearSelectedStock: () => {
    set({ selectedStock: null, klineData: [] });
  },
}));
