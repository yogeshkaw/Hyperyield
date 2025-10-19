/**
 * React hooks for Multi-DEX router integration
 */

import { useState, useEffect, useCallback } from 'react';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface BestPriceRoute {
  dex: string;
  token_in: string;
  token_out: string;
  amount_in: number;
  expected_output: number;
  min_output: number;
  price: number;
  rate: number;
}

export interface ArbitrageOpportunity {
  token: string;
  buy_dex: string;
  buy_price: number;
  sell_dex: string;
  sell_price: number;
  profit_percent: number;
  type: 'cross_dex_arbitrage';
  estimated_gas_cost: number;
  complexity: string;
}

export interface LiquidityData {
  dex: string;
  pair_address: string;
  tvl_usd: number;
  volume_24h_usd: number;
  market_share: number;
}

export interface YieldOpportunity {
  dex: string;
  pair_address: string;
  estimated_apy: number;
  tvl_usd: number;
  volume_24h_usd: number;
  features: string[];
}

export interface DEXInfo {
  name: string;
  router_address: string;
  api_url: string;
  supported: boolean;
  description: string;
}

/**
 * Hook for finding best price across DEXes
 */
export function useBestPrice(
  tokenIn: string | null,
  tokenOut: string | null,
  amountIn: number | null
) {
  const [bestRoute, setBestRoute] = useState<BestPriceRoute | null>(null);
  const [alternativeRoutes, setAlternativeRoutes] = useState<BestPriceRoute[]>([]);
  const [priceImprovement, setPriceImprovement] = useState<number>(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchBestPrice = useCallback(async () => {
    if (!tokenIn || !tokenOut || !amountIn || amountIn <= 0) {
      setBestRoute(null);
      setAlternativeRoutes([]);
      return;
    }

    try {
      setLoading(true);
      const response = await fetch(
        `${API_BASE}/api/multi-dex/best-price?token_in=${tokenIn}&token_out=${tokenOut}&amount_in=${amountIn}`
      );

      if (!response.ok) throw new Error('Failed to fetch best price');

      const data = await response.json();

      if (data.found) {
        setBestRoute(data.best_route);
        setAlternativeRoutes(data.alternative_routes || []);
        setPriceImprovement(data.price_improvement || 0);
      }

      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch best price');
    } finally {
      setLoading(false);
    }
  }, [tokenIn, tokenOut, amountIn]);

  useEffect(() => {
    fetchBestPrice();
  }, [fetchBestPrice]);

  return {
    bestRoute,
    alternativeRoutes,
    priceImprovement,
    loading,
    error,
    refresh: fetchBestPrice
  };
}

/**
 * Hook for cross-DEX arbitrage opportunities
 */
export function useCrossDEXArbitrage(
  tokenId: string | null,
  minProfitPercent: number = 0.5,
  refreshInterval: number = 60000
) {
  const [opportunities, setOpportunities] = useState<ArbitrageOpportunity[]>([]);
  const [bestProfit, setBestProfit] = useState<number>(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!tokenId) {
      setOpportunities([]);
      return;
    }

    let isMounted = true;

    const fetchOpportunities = async () => {
      try {
        setLoading(true);
        const response = await fetch(
          `${API_BASE}/api/multi-dex/arbitrage/${tokenId}?min_profit=${minProfitPercent}`
        );

        if (!response.ok) throw new Error('Failed to fetch arbitrage opportunities');

        const data = await response.json();

        if (isMounted) {
          setOpportunities(data.opportunities || []);
          setBestProfit(data.best_profit || 0);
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

  return { opportunities, bestProfit, loading, error };
}

/**
 * Hook for comparing token prices across DEXes
 */
export function useComparePrices(tokenId: string | null) {
  const [prices, setPrices] = useState<Array<{dex: string; price: number}>>([]);
  const [spread, setSpread] = useState<number>(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchPrices = useCallback(async () => {
    if (!tokenId) {
      setPrices([]);
      return;
    }

    try {
      setLoading(true);
      const response = await fetch(`${API_BASE}/api/multi-dex/compare-prices/${tokenId}`);

      if (!response.ok) throw new Error('Failed to fetch prices');

      const data = await response.json();
      setPrices(data.prices || []);
      setSpread(data.price_spread_percent || 0);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to compare prices');
    } finally {
      setLoading(false);
    }
  }, [tokenId]);

  useEffect(() => {
    fetchPrices();
  }, [fetchPrices]);

  return { prices, spread, loading, error, refresh: fetchPrices };
}

/**
 * Hook for liquidity aggregation across DEXes
 */
export function useLiquidityAggregation(tokenA: string | null, tokenB: string | null) {
  const [totalTVL, setTotalTVL] = useState<number>(0);
  const [totalVolume24h, setTotalVolume24h] = useState<number>(0);
  const [dexBreakdown, setDexBreakdown] = useState<LiquidityData[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchLiquidity = useCallback(async () => {
    if (!tokenA || !tokenB) {
      setDexBreakdown([]);
      return;
    }

    try {
      setLoading(true);
      const response = await fetch(`${API_BASE}/api/multi-dex/liquidity/${tokenA}/${tokenB}`);

      if (!response.ok) throw new Error('Failed to fetch liquidity');

      const data = await response.json();
      setTotalTVL(data.total_tvl_usd || 0);
      setTotalVolume24h(data.total_volume_24h_usd || 0);
      setDexBreakdown(data.dex_breakdown || []);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch liquidity');
    } finally {
      setLoading(false);
    }
  }, [tokenA, tokenB]);

  useEffect(() => {
    fetchLiquidity();
  }, [fetchLiquidity]);

  return {
    totalTVL,
    totalVolume24h,
    dexBreakdown,
    loading,
    error,
    refresh: fetchLiquidity
  };
}

/**
 * Hook for finding best yield opportunities
 */
export function useBestYield(
  tokenA: string | null,
  tokenB: string | null,
  amountA: number | null,
  amountB: number | null
) {
  const [bestOpportunity, setBestOpportunity] = useState<YieldOpportunity | null>(null);
  const [alternatives, setAlternatives] = useState<YieldOpportunity[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchBestYield = useCallback(async () => {
    if (!tokenA || !tokenB || !amountA || !amountB) {
      setBestOpportunity(null);
      setAlternatives([]);
      return;
    }

    try {
      setLoading(true);
      const response = await fetch(
        `${API_BASE}/api/multi-dex/best-yield?token_a=${tokenA}&token_b=${tokenB}&amount_a=${amountA}&amount_b=${amountB}`
      );

      if (!response.ok) throw new Error('Failed to fetch yield opportunities');

      const data = await response.json();

      if (data.found) {
        setBestOpportunity(data.best_opportunity);
        setAlternatives(data.alternative_opportunities || []);
      }

      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch yield');
    } finally {
      setLoading(false);
    }
  }, [tokenA, tokenB, amountA, amountB]);

  useEffect(() => {
    fetchBestYield();
  }, [fetchBestYield]);

  return {
    bestOpportunity,
    alternatives,
    loading,
    error,
    refresh: fetchBestYield
  };
}

/**
 * Hook for multi-DEX market overview
 */
export function useMultiDEXOverview() {
  const [totalTVL, setTotalTVL] = useState<number>(0);
  const [totalVolume24h, setTotalVolume24h] = useState<number>(0);
  const [dexBreakdown, setDexBreakdown] = useState<Array<{
    dex: string;
    tvl_usd: number;
    volume_24h_usd: number;
    active_pairs: number;
  }>>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchOverview = async () => {
      try {
        const response = await fetch(`${API_BASE}/api/multi-dex/market-overview`);
        if (!response.ok) throw new Error('Failed to fetch overview');

        const data = await response.json();
        setTotalTVL(data.total_tvl_usd || 0);
        setTotalVolume24h(data.total_volume_24h_usd || 0);
        setDexBreakdown(data.dex_breakdown || []);
      } catch (err) {
        console.error('Failed to fetch market overview:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchOverview();
  }, []);

  return { totalTVL, totalVolume24h, dexBreakdown, loading };
}

/**
 * Hook for available DEXes
 */
export function useAvailableDEXes() {
  const [dexes, setDexes] = useState<DEXInfo[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDEXes = async () => {
      try {
        const response = await fetch(`${API_BASE}/api/multi-dex/dexes`);
        if (!response.ok) throw new Error('Failed to fetch DEXes');

        const data = await response.json();
        setDexes(data.dexes || []);
      } catch (err) {
        console.error('Failed to fetch DEXes:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchDEXes();
  }, []);

  return { dexes, loading };
}
