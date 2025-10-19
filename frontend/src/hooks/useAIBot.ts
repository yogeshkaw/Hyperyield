"use client";

import { useState, useEffect, useCallback } from 'react';
import { useWebSocket } from './useWebSocketAIBot';

interface BotConfig {
  risk_level: 'low' | 'medium' | 'high';
  max_trade_size?: number;
}

interface BotSession {
  session_id: string;
  risk_level: string;
  ai_decision: {
    selected_strategy: string;
    confidence: number;
    reasoning: string;
    thought_process: string[];
  };
  websocket_url: string;
}

interface ActivityMessage {
  type: string;
  timestamp: string;
  data: any;
}

export function useAIBot(walletAddress: string, permissions: any) {
  const [isRunning, setIsRunning] = useState(false);
  const [session, setSession] = useState<BotSession | null>(null);
  const [messages, setMessages] = useState<ActivityMessage[]>([]);
  const [stats, setStats] = useState({
    totalTrades: 0,
    successfulTrades: 0,
    totalProfit: 0,
    strategySwitches: 0
  });

  // WebSocket connection
  const {
    isConnected,
    lastMessage,
    connect,
    disconnect
  } = useWebSocket(session?.session_id || '');

  // Handle incoming WebSocket messages
  useEffect(() => {
    if (lastMessage) {
      setMessages(prev => [...prev, lastMessage]);

      // Update stats
      if (lastMessage.type === 'trade_completed') {
        setStats(prev => ({
          ...prev,
          totalTrades: prev.totalTrades + 1,
          successfulTrades: lastMessage.data.success
            ? prev.successfulTrades + 1
            : prev.successfulTrades,
          totalProfit: prev.totalProfit + (lastMessage.data.profit || 0)
        }));
      }

      if (lastMessage.type === 'strategy_switched') {
        setStats(prev => ({
          ...prev,
          strategySwitches: prev.strategySwitches + 1
        }));
      }
    }
  }, [lastMessage]);

  // Start bot
  const startBot = useCallback(async (config: BotConfig) => {
    try {
      const response = await fetch('http://localhost:8000/api/monitoring/start', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          user_id: walletAddress,
          wallet_address: walletAddress,
          permission_id: permissions?.id || 'demo_permission',
          permissions: permissions || {
            max_trade_size: 5000,
            max_daily_volume: 50000,
            allowed_protocols: ['xExchange', 'JewelSwap'],
            allowed_actions: ['swap', 'add_liquidity'],
            allowed_tokens: ['EGLD-000000', 'USDC-c76f1f', 'MEX-455c57']
          },
          risk_level: config.risk_level,
          max_trade_size: config.max_trade_size,
          use_realtime_monitor: true
        })
      });

      if (!response.ok) {
        throw new Error('Failed to start bot');
      }

      const data = await response.json();
      setSession(data);
      setIsRunning(true);
      setMessages([]);

      // Connect to WebSocket
      connect();

      return data;
    } catch (error) {
      console.error('Failed to start bot:', error);
      throw error;
    }
  }, [walletAddress, permissions, connect]);

  // Stop bot
  const stopBot = useCallback(async () => {
    if (!session) return;

    try {
      const response = await fetch('http://localhost:8000/api/monitoring/stop', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          session_id: session.session_id
        })
      });

      if (!response.ok) {
        throw new Error('Failed to stop bot');
      }

      const data = await response.json();

      setIsRunning(false);
      disconnect();

      return data;
    } catch (error) {
      console.error('Failed to stop bot:', error);
      throw error;
    }
  }, [session, disconnect]);

  // Get session status
  const getStatus = useCallback(async () => {
    if (!session) return null;

    try {
      const response = await fetch(
        `http://localhost:8000/api/monitoring/status/${session.session_id}`
      );

      if (!response.ok) {
        throw new Error('Failed to get status');
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to get status:', error);
      return null;
    }
  }, [session]);

  return {
    isRunning,
    session,
    messages,
    stats,
    isConnected,
    startBot,
    stopBot,
    getStatus
  };
}
