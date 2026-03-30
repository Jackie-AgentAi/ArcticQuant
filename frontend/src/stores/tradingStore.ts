import { create } from 'zustand';
import { tradingService, Order, Position, Account } from '../services/tradingService';

interface TradingState {
  account: Account | null;
  positions: Position[];
  orders: Order[];
  loading: boolean;
  error: string | null;
  
  fetchAccount: () => Promise<void>;
  fetchPositions: () => Promise<void>;
  fetchOrders: (params?: any) => Promise<void>;
  submitOrder: (data: any) => Promise<Order>;
  cancelOrder: (orderId: string) => Promise<void>;
}

export const useTradingStore = create<TradingState>((set, get) => ({
  account: null,
  positions: [],
  orders: [],
  loading: false,
  error: null,

  fetchAccount: async () => {
    set({ loading: true });
    try {
      const account = await tradingService.getAccount();
      set({ account, loading: false });
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  fetchPositions: async () => {
    set({ loading: true });
    try {
      const positions = await tradingService.getPositions();
      set({ positions, loading: false });
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  fetchOrders: async (params) => {
    set({ loading: true });
    try {
      const orders = await tradingService.getOrders(params);
      set({ orders, loading: false });
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  submitOrder: async (data) => {
    set({ loading: true });
    try {
      const order = await tradingService.submitOrder(data);
      set((state) => ({
        orders: [order, ...state.orders],
        loading: false,
      }));
      return order;
    } catch (error: any) {
      set({ error: error.message, loading: false });
      throw error;
    }
  },

  cancelOrder: async (orderId) => {
    set({ loading: true });
    try {
      await tradingService.cancelOrder(orderId);
      set((state) => ({
        orders: state.orders.map((o) =>
          o.order_id === orderId ? { ...o, status: 'CANCELLED' } : o
        ),
        loading: false,
      }));
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },
}));
