/**
 * WebSocket Hook for Multi-Agent Trading Dashboard
 *
 * Provides real-time updates for:
 * - Agent status and activities
 * - Agent thinking streams
 * - Market conditions
 * - Strategy changes
 * - Trade execution events
 */

import { useEffect, useState, useCallback, useRef } from 'react';

export type AgentType = 'market_analyzer' | 'risk_manager' | 'strategy_selector' | 'execution_agent';

export type AgentState = 'idle' | 'thinking' | 'analyzing' | 'executing' | 'error';

export interface AgentActivity {
  id: string;
  agent_type: AgentType;
  timestamp: string;
  state: AgentState;
  thinking?: string;
  action?: string;
  data?: any;
}

export interface AgentMetrics {
  agent_type: AgentType;
  success_rate: number;
  avg_execution_time: number;
  total_actions: number;
  errors: number;
}

export interface MarketCondition {
  volatility: number;
  sentiment: 'bullish' | 'bearish' | 'neutral';
  liquidity: number;
  volume_24h: number;
  recommendation: string;
  timestamp: string;
}

export interface StrategyUpdate {
  current_strategy: string;
  previous_strategy?: string;
  reason: string;
  timestamp: string;
  ai_confidence: number;
}

export interface TradeEvent {
  id: string;
  type: 'buy' | 'sell' | 'swap';
  token_in: string;
  token_out: string;
  amount_in: number;
  amount_out: number;
  status: 'pending' | 'executing' | 'completed' | 'failed';
  timestamp: string;
  agent: AgentType;
}

const WS_BASE_URL = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000/ws';

export function useAgentWebSocket(credentialId: string | null) {
  const [isConnected, setIsConnected] = useState(false);
  const [connectionError, setConnectionError] = useState<string | null>(null);
  const [agentActivities, setAgentActivities] = useState<Map<AgentType, AgentActivity>>(new Map());
  const [agentMetrics, setAgentMetrics] = useState<Map<AgentType, AgentMetrics>>(new Map());
  const [marketConditions, setMarketConditions] = useState<MarketCondition | null>(null);
  const [strategyUpdate, setStrategyUpdate] = useState<StrategyUpdate | null>(null);
  const [tradeEvents, setTradeEvents] = useState<TradeEvent[]>([]);
  const [communicationLog, setCommunicationLog] = useState<Array<{
    timestamp: string;
    from: AgentType;
    to: AgentType;
    message: string;
  }>>([]);

  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | undefined>(undefined);
  const reconnectAttemptsRef = useRef(0);
  const maxReconnectAttempts = 5;

  const connect = useCallback(() => {
    // Skip if no credential or already connected
    if (!credentialId || wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    // Skip on server side
    if (typeof window === 'undefined') {
      return;
    }

    try {
      const wsUrl = `${WS_BASE_URL}/agents/${credentialId}`;
      console.log('Connecting to agent WebSocket:', wsUrl);

      const ws = new WebSocket(wsUrl);
      wsRef.current = ws;

      ws.onopen = () => {
        console.log('Agent WebSocket connected');
        setIsConnected(true);
        setConnectionError(null);
        reconnectAttemptsRef.current = 0;
      };

      ws.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          handleMessage(message);
        } catch (error) {
          console.error('Failed to parse WebSocket message:', error);
        }
      };

      ws.onerror = (error) => {
        console.error('Agent WebSocket error:', error);
        setConnectionError('WebSocket connection error');
      };

      ws.onclose = () => {
        console.log('Agent WebSocket disconnected');
        setIsConnected(false);

        // Attempt reconnection
        if (reconnectAttemptsRef.current < maxReconnectAttempts) {
          reconnectAttemptsRef.current++;
          const delay = Math.min(1000 * Math.pow(2, reconnectAttemptsRef.current), 30000);
          console.log(`Reconnecting in ${delay}ms (attempt ${reconnectAttemptsRef.current})`);

          reconnectTimeoutRef.current = setTimeout(() => {
            connect();
          }, delay);
        } else {
          setConnectionError('Failed to connect after multiple attempts');
        }
      };
    } catch (error) {
      console.error('Failed to create WebSocket connection:', error);
      setConnectionError('Failed to establish connection');
    }
  }, [credentialId]);

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
    }

    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }

    setIsConnected(false);
    reconnectAttemptsRef.current = 0;
  }, []);

  const handleMessage = useCallback((message: any) => {
    const { type, data } = message;

    switch (type) {
      case 'agent_activity':
        handleAgentActivity(data);
        break;
      case 'agent_metrics':
        handleAgentMetrics(data);
        break;
      case 'market_conditions':
        setMarketConditions(data);
        break;
      case 'strategy_update':
        setStrategyUpdate(data);
        break;
      case 'trade_event':
        handleTradeEvent(data);
        break;
      case 'agent_communication':
        handleAgentCommunication(data);
        break;
      default:
        console.log('Unknown message type:', type);
    }
  }, []);

  const handleAgentActivity = useCallback((activity: AgentActivity) => {
    setAgentActivities(prev => {
      const updated = new Map(prev);
      updated.set(activity.agent_type, activity);
      return updated;
    });
  }, []);

  const handleAgentMetrics = useCallback((metrics: AgentMetrics) => {
    setAgentMetrics(prev => {
      const updated = new Map(prev);
      updated.set(metrics.agent_type, metrics);
      return updated;
    });
  }, []);

  const handleTradeEvent = useCallback((event: TradeEvent) => {
    setTradeEvents(prev => {
      // Keep last 50 events
      const updated = [event, ...prev].slice(0, 50);
      return updated;
    });
  }, []);

  const handleAgentCommunication = useCallback((data: any) => {
    setCommunicationLog(prev => {
      // Keep last 100 messages
      const updated = [data, ...prev].slice(0, 100);
      return updated;
    });
  }, []);

  const sendMessage = useCallback((type: string, data: any) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type, data }));
    } else {
      console.warn('Cannot send message: WebSocket not connected');
    }
  }, []);

  // Connect on mount and when credentialId changes
  useEffect(() => {
    connect();
    return () => disconnect();
  }, [connect, disconnect]);

  return {
    isConnected,
    connectionError,
    agentActivities,
    agentMetrics,
    marketConditions,
    strategyUpdate,
    tradeEvents,
    communicationLog,
    sendMessage,
    reconnect: connect,
  };
}

/**
 * Hook for monitoring a specific agent
 */
export function useAgentMonitor(credentialId: string | null, agentType: AgentType) {
  const { agentActivities, agentMetrics, isConnected } = useAgentWebSocket(credentialId);

  const activity = agentActivities.get(agentType);
  const metrics = agentMetrics.get(agentType);

  return {
    activity,
    metrics,
    isConnected,
  };
}
