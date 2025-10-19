/**
 * React hooks for WebSocket integration
 *
 * Features:
 * - Real-time price updates
 * - Agent status streaming
 * - Market data updates
 * - Connection status tracking
 * - Automatic cleanup
 */

import { useEffect, useState, useCallback, useRef } from 'react';
import { wsClient, ConnectionStatus } from '@/lib/websocket-client';

/**
 * Hook for WebSocket connection status
 */
export function useWebSocketStatus() {
  const [status, setStatus] = useState<ConnectionStatus>('disconnected');
  const [isConnected, setIsConnected] = useState(false);

  useEffect(() => {
    // Only run in browser
    if (typeof window === 'undefined') {
      return;
    }

    const unsubscribe = wsClient.onStatusChange((newStatus: ConnectionStatus) => {
      setStatus(newStatus);
      setIsConnected(newStatus === 'connected');
    });

    return unsubscribe;
  }, []);

  const connect = useCallback(() => {
    if (typeof window !== 'undefined') {
      wsClient.connect();
    }
  }, []);

  const disconnect = useCallback(() => {
    if (typeof window !== 'undefined') {
      wsClient.disconnect();
    }
  }, []);

  return { status, isConnected, connect, disconnect };
}

/**
 * Hook for real-time token price updates
 *
 * @param tokenId - Token ID to subscribe to (e.g., "EGLD-000000")
 * @param enabled - Whether to enable the subscription
 */
export function useRealtimePrice(tokenId: string | null, enabled: boolean = true) {
  const [price, setPrice] = useState<number | null>(null);
  const [previousPrice, setPreviousPrice] = useState<number | null>(null);
  const [changePercent, setChangePercent] = useState<number>(0);
  const [lastUpdate, setLastUpdate] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // Skip if not in browser
    if (typeof window === 'undefined') {
      return;
    }

    if (!tokenId || !enabled) {
      return;
    }

    const handlePriceUpdate = (data: any) => {
      if (data.token_id === tokenId) {
        setPreviousPrice(price);
        setPrice(data.price);
        setChangePercent(data.change_percent || 0);
        setLastUpdate(data.timestamp);
        setError(null);
      }
    };

    // Subscribe to price updates
    wsClient.subscribe('price', tokenId, handlePriceUpdate)
      .catch((err: any) => {
        console.error('Failed to subscribe to price:', err);
        setError(err?.message || 'Subscription failed');
      });

    // Cleanup on unmount
    return () => {
      if (typeof window !== 'undefined') {
        wsClient.unsubscribe('price', tokenId);
      }
    };
  }, [tokenId, enabled]);

  return {
    price,
    previousPrice,
    changePercent,
    lastUpdate,
    error,
    isLoading: price === null && error === null
  };
}

/**
 * Hook for subscribing to all price updates
 *
 * @param enabled - Whether to enable the subscription
 */
export function useRealtimeAllPrices(enabled: boolean = true) {
  const [prices, setPrices] = useState<Map<string, {
    price: number;
    changePercent: number;
    timestamp: string;
  }>>(new Map());
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // Skip if not in browser
    if (typeof window === 'undefined') {
      return;
    }

    if (!enabled) {
      return;
    }

    const handlePriceUpdate = (data: any) => {
      setPrices((prev) => {
        const updated = new Map(prev);
        updated.set(data.token_id, {
          price: data.price,
          changePercent: data.change_percent || 0,
          timestamp: data.timestamp
        });
        return updated;
      });
      setError(null);
    };

    // Subscribe to all prices using wildcard
    wsClient.subscribe('price', '*', handlePriceUpdate)
      .catch((err: any) => {
        console.error('Failed to subscribe to all prices:', err);
        setError(err?.message || 'Subscription failed');
      });

    return () => {
      if (typeof window !== 'undefined') {
        wsClient.unsubscribe('price', '*');
      }
    };
  }, [enabled]);

  return { prices, error };
}

/**
 * Hook for real-time agent status updates
 *
 * @param agentId - Agent/credential ID to monitor
 * @param enabled - Whether to enable the subscription
 */
export function useRealtimeAgentStatus(agentId: string | null, enabled: boolean = true) {
  const [status, setStatus] = useState<string | null>(null);
  const [data, setData] = useState<any>(null);
  const [lastUpdate, setLastUpdate] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // Skip if not in browser
    if (typeof window === 'undefined') {
      return;
    }

    if (!agentId || !enabled) {
      return;
    }

    const handleAgentUpdate = (message: any) => {
      if (message.agent_id === agentId) {
        setStatus(message.status);
        setData(message.data);
        setLastUpdate(message.timestamp);
        setError(null);
      }
    };

    // Subscribe to agent updates
    wsClient.subscribe('agent', agentId, handleAgentUpdate)
      .catch((err: any) => {
        console.error('Failed to subscribe to agent:', err);
        setError(err?.message || 'Subscription failed');
      });

    return () => {
      if (typeof window !== 'undefined') {
        wsClient.unsubscribe('agent', agentId);
      }
    };
  }, [agentId, enabled]);

  return {
    status,
    data,
    lastUpdate,
    error,
    isLoading: status === null && error === null
  };
}

/**
 * Hook for real-time market overview updates
 *
 * @param enabled - Whether to enable the subscription
 */
export function useRealtimeMarketOverview(enabled: boolean = true) {
  const [marketData, setMarketData] = useState<any>(null);
  const [lastUpdate, setLastUpdate] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // Skip if not in browser
    if (typeof window === 'undefined') {
      return;
    }

    if (!enabled) {
      return;
    }

    const handleMarketUpdate = (message: any) => {
      setMarketData(message.data);
      setLastUpdate(message.timestamp);
      setError(null);
    };

    // Subscribe to market updates
    wsClient.subscribe('market', 'overview', handleMarketUpdate)
      .catch((err: any) => {
        console.error('Failed to subscribe to market:', err);
        setError(err?.message || 'Subscription failed');
      });

    return () => {
      if (typeof window !== 'undefined') {
        wsClient.unsubscribe('market', 'overview');
      }
    };
  }, [enabled]);

  return { marketData, lastUpdate, error };
}

/**
 * Hook for custom WebSocket message handling
 *
 * @param messageType - Type of message to listen for
 * @param handler - Callback function to handle the message
 * @param enabled - Whether to enable the handler
 */
export function useWebSocketMessage(
  messageType: string,
  handler: (data: any) => void,
  enabled: boolean = true
) {
  const handlerRef = useRef(handler);

  // Update handler ref when it changes
  useEffect(() => {
    handlerRef.current = handler;
  }, [handler]);

  useEffect(() => {
    if (!enabled) {
      return;
    }

    const wrappedHandler = (data: any) => {
      handlerRef.current(data);
    };

    const unsubscribe = wsClient.on(messageType, wrappedHandler);

    return unsubscribe;
  }, [messageType, enabled]);
}

/**
 * Hook for WebSocket connection statistics
 */
export function useWebSocketStats() {
  const [stats, setStats] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const fetchStats = useCallback(async () => {
    setLoading(true);
    try {
      const data = await wsClient.getStats();
      setStats(data);
    } catch (error) {
      console.error('Failed to fetch WebSocket stats:', error);
    } finally {
      setLoading(false);
    }
  }, []);

  return { stats, loading, fetchStats };
}

/**
 * Hook for periodic price updates with WebSocket fallback
 *
 * Combines WebSocket (primary) with polling (fallback) for reliability
 */
export function useHybridPriceUpdates(tokenId: string | null, pollingInterval: number = 30000) {
  const { price: wsPrice, error: wsError } = useRealtimePrice(tokenId, true);
  const [price, setPrice] = useState<number | null>(null);
  const [source, setSource] = useState<'websocket' | 'polling' | null>(null);

  // Use WebSocket price if available
  useEffect(() => {
    if (wsPrice !== null) {
      setPrice(wsPrice);
      setSource('websocket');
    }
  }, [wsPrice]);

  // Fallback to polling if WebSocket fails
  useEffect(() => {
    if (wsError && tokenId) {
      const interval = setInterval(async () => {
        try {
          // Fallback to HTTP API
          const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/xexchange/price/${tokenId}`);
          const data = await response.json();
          setPrice(data.price);
          setSource('polling');
        } catch (error) {
          console.error('Polling fallback failed:', error);
        }
      }, pollingInterval);

      return () => clearInterval(interval);
    }
  }, [wsError, tokenId, pollingInterval]);

  return { price, source };
}
