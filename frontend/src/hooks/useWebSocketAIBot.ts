/**
 * WebSocket hook for AI Bot real-time streaming
 *
 * Connects to AI bot session and receives real-time activity messages
 */

import { useEffect, useState, useCallback, useRef } from 'react';

interface ActivityMessage {
  type: string;
  timestamp: string;
  data: any;
}

export function useWebSocket(sessionId: string) {
  const [isConnected, setIsConnected] = useState(false);
  const [lastMessage, setLastMessage] = useState<ActivityMessage | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const reconnectAttemptsRef = useRef(0);
  const maxReconnectAttempts = 5;

  const connect = useCallback(() => {
    if (!sessionId) {
      console.warn('Cannot connect: no session ID provided');
      return;
    }

    // Skip if already connected
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    try {
      const wsUrl = `ws://localhost:8000/api/ws?session_id=${sessionId}`;
      console.log('Connecting to WebSocket:', wsUrl);

      const ws = new WebSocket(wsUrl);

      ws.onopen = () => {
        console.log('WebSocket connected');
        setIsConnected(true);
        reconnectAttemptsRef.current = 0;

        // Subscribe to AI bot activity for this session
        ws.send(JSON.stringify({
          type: 'subscribe',
          subscription_type: 'agent',
          subscription_id: sessionId
        }));
      };

      ws.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);

          // Handle different message types
          if (message.type === 'subscription_confirmed') {
            console.log('Subscription confirmed:', message);
          } else if (message.type === 'connected') {
            console.log('WebSocket handshake complete');
          } else if (message.type === 'agent_update') {
            // Agent update messages contain the AI activity
            const activityMessage: ActivityMessage = {
              type: message.data?.action_type || message.status,
              timestamp: message.timestamp,
              data: message.data
            };
            setLastMessage(activityMessage);
          } else {
            // Generic message handling
            setLastMessage({
              type: message.type,
              timestamp: message.timestamp || new Date().toISOString(),
              data: message.data || message
            });
          }
        } catch (error) {
          console.error('Failed to parse WebSocket message:', error);
        }
      };

      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        setIsConnected(false);
      };

      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setIsConnected(false);
        wsRef.current = null;

        // Auto-reconnect if not manually disconnected
        if (reconnectAttemptsRef.current < maxReconnectAttempts) {
          reconnectAttemptsRef.current += 1;
          const delay = Math.min(1000 * Math.pow(2, reconnectAttemptsRef.current), 30000);
          console.log(`Reconnecting in ${delay}ms (attempt ${reconnectAttemptsRef.current})`);

          reconnectTimeoutRef.current = setTimeout(() => {
            connect();
          }, delay);
        } else {
          console.error('Max reconnection attempts reached');
        }
      };

      wsRef.current = ws;
    } catch (error) {
      console.error('Failed to create WebSocket connection:', error);
      setIsConnected(false);
    }
  }, [sessionId]);

  const disconnect = useCallback(() => {
    // Clear reconnect timeout
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    // Close WebSocket
    if (wsRef.current) {
      // Set attempts to max to prevent auto-reconnect
      reconnectAttemptsRef.current = maxReconnectAttempts;

      try {
        wsRef.current.close();
      } catch (error) {
        console.error('Error closing WebSocket:', error);
      }

      wsRef.current = null;
    }

    setIsConnected(false);
  }, []);

  // Auto-connect when sessionId changes
  useEffect(() => {
    if (sessionId) {
      connect();
    }

    return () => {
      disconnect();
    };
  }, [sessionId, connect, disconnect]);

  return {
    isConnected,
    lastMessage,
    connect,
    disconnect
  };
}
