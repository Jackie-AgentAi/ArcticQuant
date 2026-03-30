import { useState, useEffect, useCallback } from 'react';
import { stockService } from '../services/stockService';
import type { StockInfo, KlineData, FactorData } from '../types/stock';

interface UseStockDataReturn {
  stockInfo: StockInfo | null;
  klineData: KlineData[];
  factorData: FactorData[];
  loading: boolean;
  error: string | null;
  refresh: () => Promise<void>;
}

export function useStockData(code: string): UseStockDataReturn {
  const [stockInfo, setStockInfo] = useState<StockInfo | null>(null);
  const [klineData, setKlineData] = useState<KlineData[]>([]);
  const [factorData, setFactorData] = useState<FactorData[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchData = useCallback(async () => {
    if (!code) return;

    setLoading(true);
    setError(null);

    try {
      const [info, klines, factors] = await Promise.all([
        stockService.getStockInfo(code),
        stockService.getKlineData(code),
        stockService.getFactors(code),
      ]);

      setStockInfo(info);
      setKlineData(klines);
      setFactorData(factors);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to fetch stock data');
    } finally {
      setLoading(false);
    }
  }, [code]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  return {
    stockInfo,
    klineData,
    factorData,
    loading,
    error,
    refresh: fetchData,
  };
}

interface UseStockListReturn {
  stocks: StockInfo[];
  loading: boolean;
  error: string | null;
  hasMore: boolean;
  loadMore: () => Promise<void>;
}

export function useStockList(
  market?: string,
  industry?: string
): UseStockListReturn {
  const [stocks, setStocks] = useState<StockInfo[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [offset, setOffset] = useState(0);
  const [hasMore, setHasMore] = useState(true);
  const limit = 100;

  const fetchStocks = useCallback(async (reset = false) => {
    setLoading(true);
    setError(null);

    try {
      const currentOffset = reset ? 0 : offset;
      const result = await stockService.getStockList({
        market,
        industry,
        limit,
        offset: currentOffset,
      });

      if (reset) {
        setStocks(result.items);
        setOffset(limit);
      } else {
        setStocks((prev) => [...prev, ...result.items]);
        setOffset((prev) => prev + limit);
      }

      setHasMore(result.items.length === limit);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to fetch stocks');
    } finally {
      setLoading(false);
    }
  }, [market, industry, offset]);

  useEffect(() => {
    fetchStocks(true);
  }, [market, industry]);

  const loadMore = useCallback(() => fetchStocks(false), [fetchStocks]);

  return { stocks, loading, error, hasMore, loadMore };
}

export default useStockData;
