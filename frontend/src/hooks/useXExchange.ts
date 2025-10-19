/**
 * React hooks for xExchange integration
 */

import { useState, useEffect, useCallback, useRef } from 'react';
import { xexchangeClient, PairData, MarketOverview, ArbitrageOpportunity, PriceHistory } from '@/lib/xexchange-client';

/**
 * Hook for fetching and updating token price
 */
export function useTokenPrice(tokenId: string | null, refreshInterval: number = 30000) {
  const [price, setPrice] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!tokenId) {
      setLoading(false);
      return;
    }

    let isMounted = true;

    const fetchPrice = async () => {
      try {
        setLoading(true);
        const newPrice = await xexchangeClient.getTokenPrice(tokenId);
        if (isMounted) {
          setPrice(newPrice);
          setError(null);
        }
      } catch (err) {
        if (isMounted) {
          setError(err instanceof Error ? err.message : 'Failed to fetch price');
        }
      } finally {
        if (isMounted) {
          setLoading(false);
        }
      }
    };

    fetchPrice();
    const interval = setInterval(fetchPrice, refreshInterval);

    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, [tokenId, refreshInterval]);

  return { price, loading, error };
}

/**
 * Hook for fetching pair data
 */
export function usePairData(baseToken: string | null, quoteToken: string | null) {
  const [pair, setPair] = useState<PairData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchPair = useCallback(async () => {
    if (!baseToken || !quoteToken) {
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      const data = await xexchangeClient.getPairData(baseToken, quoteToken);
      setPair(data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch pair');
    } finally {
      setLoading(false);
    }
  }, [baseToken, quoteToken]);

  useEffect(() => {
    fetchPair();
  }, [fetchPair]);

  return { pair, loading, error, refresh: fetchPair };
}

/**
 * Hook for market overview
 */
export function useMarketOverview(refreshInterval: number = 300000) {
  const [overview, setOverview] = useState<MarketOverview | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let isMounted = true;

    const fetchOverview = async () => {
      try {
        setLoading(true);
        const data = await xexchangeClient.getMarketOverview();
        if (isMounted) {
          setOverview(data);
          setError(null);
        }
      } catch (err) {
        if (isMounted) {
          setError(err instanceof Error ? err.message : 'Failed to fetch overview');
        }
      } finally {
        if (isMounted) {
          setLoading(false);
        }
      }
    };

    fetchOverview();
    const interval = setInterval(fetchOverview, refreshInterval);

    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, [refreshInterval]);

  return { overview, loading, error };
}

/**
 * Hook for all pairs
 */
export function useAllPairs(limit: number = 50) {
  const [pairs, setPairs] = useState<PairData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchPairs = useCallback(async () => {
    try {
      setLoading(true);
      const data = await xexchangeClient.getAllPairs(limit);
      setPairs(data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch pairs');
    } finally {
      setLoading(false);
    }
  }, [limit]);

  useEffect(() => {
    fetchPairs();
  }, [fetchPairs]);

  return { pairs, loading, error, refresh: fetchPairs };
}

/**
 * Hook for arbitrage opportunities
 */
export function useArbitrageOpportunities(
  tokenId: string | null,
  minProfitPercent: number = 1.0,
  refreshInterval: number = 60000
) {
  const [opportunities, setOpportunities] = useState<ArbitrageOpportunity[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!tokenId) {
      setLoading(false);
      return;
    }

    let isMounted = true;

    const fetchOpportunities = async () => {
      try {
        setLoading(true);
        const data = await xexchangeClient.findArbitrageOpportunities(tokenId, minProfitPercent);
        if (isMounted) {
          setOpportunities(data);
          setError(null);
        }
      } catch (err) {
        if (isMounted) {
          setError(err instanceof Error ? err.message : 'Failed to fetch opportunities');
        }
      } finally {
        if (isMounted) {
          setLoading(false);
        }
      }
    };

    fetchOpportunities();
    const interval = setInterval(fetchOpportunities, refreshInterval);

    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, [tokenId, minProfitPercent, refreshInterval]);

  return { opportunities, loading, error };
}

/**
 * Hook for price history (for charts)
 */
export function usePriceHistory(
  tokenId: string | null,
  interval: '1m' | '5m' | '1h' | '1d' | '1w' | '1M' = '1h',
  limit: number = 100
) {
  const [history, setHistory] = useState<PriceHistory[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchHistory = useCallback(async () => {
    if (!tokenId) {
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      // Map new intervals to supported backend intervals
      let backendInterval: '1m' | '5m' | '15m' | '1h' | '4h' | '1d' = interval as any;
      let adjustedLimit = limit;

      // Handle new intervals
      if (interval === '1w') {
        backendInterval = '1d';
        adjustedLimit = 7; // 7 days for 1 week
      } else if (interval === '1M') {
        backendInterval = '1d';
        adjustedLimit = 31; // 31 days for 1 month
      }

      // Ensure minimum limit for backend validation
      if (adjustedLimit < 10 && (interval === '1w' || interval === '1M')) {
        // For 1w or 1M, ensure we have enough points
        adjustedLimit = interval === '1M' ? 31 : 10;
      }

      const data = await xexchangeClient.getPriceHistory(tokenId, backendInterval, adjustedLimit);
      setHistory(data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }, [tokenId, interval, limit]);

  useEffect(() => {
    fetchHistory();
  }, [fetchHistory]);

  return { history, loading, error, refresh: fetchHistory };
}

/**
 * Hook for real-time price updates via polling
 */
export function useRealtimePrice(tokenId: string | null, intervalMs: number = 5000) {
  const [price, setPrice] = useState<number | null>(null);
  const [previousPrice, setPreviousPrice] = useState<number | null>(null);
  const [priceChange, setPriceChange] = useState<number>(0);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!tokenId) return;

    let isMounted = true;

    const updatePrice = async () => {
      try {
        const newPrice = await xexchangeClient.getTokenPrice(tokenId);
        if (isMounted) {
          if (price !== null) {
            setPreviousPrice(price);
            setPriceChange(((newPrice - price) / price) * 100);
          }
          setPrice(newPrice);
          setError(null);
        }
      } catch (err) {
        if (isMounted) {
          setError(err instanceof Error ? err.message : 'Failed to fetch price');
        }
      }
    };

    updatePrice();
    const interval = setInterval(updatePrice, intervalMs);

    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, [tokenId, intervalMs]);

  return { price, previousPrice, priceChange, error };
}
