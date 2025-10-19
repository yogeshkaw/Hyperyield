# WebSocket Event Schema and Architecture

## Overview

This document defines the WebSocket communication layer for real-time agent visibility and system updates. It covers connection management, event schemas, client-server protocol, and implementation details.

## WebSocket Architecture

### Connection Flow

```
Client                          Server
  │                               │
  │  1. HTTP Upgrade Request      │
  ├──────────────────────────────>│
  │     /ws?token=<auth_token>    │
  │                               │
  │  2. Validate Token            │
  │                               ├─> Verify JWT
  │                               ├─> Check permissions
  │                               │
  │  3. 101 Switching Protocols   │
  │<──────────────────────────────┤
  │                               │
  │  4. Send Initial State        │
  │<──────────────────────────────┤
  │   {type: "connection_ack"}    │
  │                               │
  │  5. Subscribe to Events       │
  ├──────────────────────────────>│
  │   {type: "subscribe"}         │
  │                               │
  │  6. Real-time Events          │
  │<──────────────────────────────┤
  │   {type: "agent_state"}       │
  │<──────────────────────────────┤
  │   {type: "trade_update"}      │
  │                               │
  │  7. Heartbeat (every 30s)     │
  ├──────────────────────────────>│
  │   {type: "ping"}              │
  │<──────────────────────────────┤
  │   {type: "pong"}              │
  │                               │
```

## Connection Management

### Connection Establishment

**Endpoint**: `wss://api.hyperyield.io/ws`

**Query Parameters**:
- `token`: JWT authentication token
- `user_id`: User identifier
- `session_id`: (Optional) Resume previous session

**Authentication**:
```typescript
interface ConnectionRequest {
  url: string;
  headers: {
    Authorization: string; // "Bearer <jwt_token>"
  };
  query: {
    user_id: string;
    session_id?: string;
  };
}
```

### Connection Acknowledgment

Sent by server immediately after successful connection.

```typescript
interface ConnectionAckMessage {
  type: "connection_ack";
  timestamp: string;
  connection_id: string;
  session_id: string;
  server_time: string;
  initial_state: {
    agents: AgentInfo[];
    active_strategy: string;
    system_status: "operational" | "degraded" | "maintenance";
  };
}
```

**Example**:
```json
{
  "type": "connection_ack",
  "timestamp": "2025-10-19T14:30:00.000Z",
  "connection_id": "conn_abc123",
  "session_id": "sess_xyz789",
  "server_time": "2025-10-19T14:30:00.000Z",
  "initial_state": {
    "agents": [
      {
        "agent_id": "market_analysis_agent_1",
        "name": "market_analysis",
        "state": "idle",
        "last_execution": "2025-10-19T14:29:30.000Z"
      },
      {
        "agent_id": "strategy_agent_1",
        "name": "strategy",
        "state": "idle",
        "last_execution": "2025-10-19T14:29:35.000Z"
      }
    ],
    "active_strategy": "dca",
    "system_status": "operational"
  }
}
```

## Client-to-Server Messages

### 1. Subscribe to Events

Client requests subscription to specific event types.

```typescript
interface SubscribeMessage {
  type: "subscribe";
  message_id: string;
  subscriptions: {
    events: EventType[];
    filters?: {
      agent_names?: string[];
      priority?: MessagePriority[];
    };
  };
}

type EventType =
  | "agent_state_change"
  | "agent_thought"
  | "agent_decision"
  | "agent_communication"
  | "strategy_change"
  | "trade_execution"
  | "system_alert"
  | "all";
```

**Example**:
```json
{
  "type": "subscribe",
  "message_id": "msg_001",
  "subscriptions": {
    "events": ["agent_state_change", "agent_thought", "trade_execution"],
    "filters": {
      "agent_names": ["market_analysis", "strategy"],
      "priority": ["high", "critical"]
    }
  }
}
```

### 2. Unsubscribe from Events

```typescript
interface UnsubscribeMessage {
  type: "unsubscribe";
  message_id: string;
  events: EventType[];
}
```

**Example**:
```json
{
  "type": "unsubscribe",
  "message_id": "msg_002",
  "events": ["agent_thought"]
}
```

### 3. Ping (Heartbeat)

Keep connection alive.

```typescript
interface PingMessage {
  type: "ping";
  timestamp: string;
}
```

**Example**:
```json
{
  "type": "ping",
  "timestamp": "2025-10-19T14:30:30.000Z"
}
```

### 4. Request State Snapshot

Request current state of all agents.

```typescript
interface StateSnapshotRequest {
  type: "request_state";
  message_id: string;
  include?: {
    agents?: boolean;
    strategy?: boolean;
    portfolio?: boolean;
    pending_trades?: boolean;
  };
}
```

**Example**:
```json
{
  "type": "request_state",
  "message_id": "msg_003",
  "include": {
    "agents": true,
    "strategy": true,
    "portfolio": true,
    "pending_trades": true
  }
}
```

### 5. Force Trade Request

Initiate manual trade (requires confirmation).

```typescript
interface ForceTradeRequest {
  type: "force_trade";
  message_id: string;
  trade: {
    action: "swap" | "add_liquidity" | "remove_liquidity";
    from_token: string;
    to_token: string;
    amount: number;
    dex: string;
    max_slippage?: number;
  };
}
```

**Example**:
```json
{
  "type": "force_trade",
  "message_id": "msg_004",
  "trade": {
    "action": "swap",
    "from_token": "USDC",
    "to_token": "EGLD",
    "amount": 100,
    "dex": "xExchange",
    "max_slippage": 0.02
  }
}
```

## Server-to-Client Messages

### 1. Agent State Change Event

```typescript
interface AgentStateChangeEvent {
  type: "agent_state_change";
  event_id: string;
  timestamp: string;
  agent: {
    agent_id: string;
    name: string;
    state: {
      previous: AgentState;
      current: AgentState;
      duration_ms: number;
    };
  };
}
```

**Example**:
```json
{
  "type": "agent_state_change",
  "event_id": "evt_001",
  "timestamp": "2025-10-19T14:30:45.123Z",
  "agent": {
    "agent_id": "market_analysis_agent_1",
    "name": "market_analysis",
    "state": {
      "previous": "idle",
      "current": "analyzing",
      "duration_ms": 0
    }
  }
}
```

### 2. Agent Thought Event

```typescript
interface AgentThoughtEvent {
  type: "agent_thought";
  event_id: string;
  timestamp: string;
  agent: {
    agent_id: string;
    name: string;
  };
  thought: {
    category: ThoughtCategory;
    content: string;
    confidence?: number;
    data?: Record<string, any>;
  };
}
```

**Example**:
```json
{
  "type": "agent_thought",
  "event_id": "evt_002",
  "timestamp": "2025-10-19T14:30:46.500Z",
  "agent": {
    "agent_id": "market_analysis_agent_1",
    "name": "market_analysis"
  },
  "thought": {
    "category": "observation",
    "content": "Fetching current market data from xExchange",
    "data": {
      "pairs": ["EGLD/USDC", "MEX/EGLD"],
      "timeframe": "5m"
    }
  }
}
```

### 3. Agent Decision Event

```typescript
interface AgentDecisionEvent {
  type: "agent_decision";
  event_id: string;
  timestamp: string;
  agent: {
    agent_id: string;
    name: string;
  };
  decision: {
    decision_type: DecisionType;
    action: string;
    rationale: string;
    confidence: number;
    alternatives?: Array<{
      action: string;
      score: number;
      rejected_reason: string;
    }>;
    data: Record<string, any>;
  };
}
```

**Example**:
```json
{
  "type": "agent_decision",
  "event_id": "evt_003",
  "timestamp": "2025-10-19T14:30:48.200Z",
  "agent": {
    "agent_id": "strategy_agent_1",
    "name": "strategy"
  },
  "decision": {
    "decision_type": "trade_proposed",
    "action": "swap_usdc_to_egld",
    "rationale": "DCA interval reached, executing scheduled purchase",
    "confidence": 0.87,
    "data": {
      "from_token": "USDC",
      "to_token": "EGLD",
      "amount": 100,
      "expected_output": 2.21
    }
  }
}
```

### 4. Strategy Change Event

```typescript
interface StrategyChangeEvent {
  type: "strategy_change";
  event_id: string;
  timestamp: string;
  strategy: {
    previous: string;
    current: string;
    reason: string;
    trigger: StrategyChangeTrigger;
    confidence: number;
  };
  market_conditions: {
    volatility_index: number;
    liquidity_usd: number;
    trend: MarketTrend;
    sentiment: string;
  };
}
```

**Example**:
```json
{
  "type": "strategy_change",
  "event_id": "evt_004",
  "timestamp": "2025-10-19T14:31:00.000Z",
  "strategy": {
    "previous": "dca",
    "current": "grid",
    "reason": "Market volatility increased to optimal range for grid trading",
    "trigger": "market_condition",
    "confidence": 0.85
  },
  "market_conditions": {
    "volatility_index": 28.5,
    "liquidity_usd": 2500000,
    "trend": "sideways",
    "sentiment": "moderate"
  }
}
```

### 5. Trade Execution Event

```typescript
interface TradeExecutionEvent {
  type: "trade_execution";
  event_id: string;
  timestamp: string;
  trade: {
    trade_id: string;
    status: TradeExecutionStatus;
    stage: ExecutionStage;
    action: string;
    from_token: string;
    to_token: string;
    amount: number;
    expected_output?: number;
    actual_output?: number;
    slippage?: number;
    error?: string;
  };
  blockchain?: {
    tx_hash: string;
    block_height: number;
    gas_used: number;
    execution_time_ms: number;
  };
}
```

**Example**:
```json
{
  "type": "trade_execution",
  "event_id": "evt_005",
  "timestamp": "2025-10-19T14:31:30.500Z",
  "trade": {
    "trade_id": "trade_xyz123",
    "status": "success",
    "stage": "confirmed",
    "action": "swap",
    "from_token": "USDC",
    "to_token": "EGLD",
    "amount": 100,
    "expected_output": 2.21,
    "actual_output": 2.19,
    "slippage": 0.009
  },
  "blockchain": {
    "tx_hash": "0xabc123def456...",
    "block_height": 12345678,
    "gas_used": 15000000,
    "execution_time_ms": 6200
  }
}
```

### 6. System Alert Event

```typescript
interface SystemAlertEvent {
  type: "system_alert";
  event_id: string;
  timestamp: string;
  alert: {
    level: "info" | "warning" | "error" | "critical";
    category: string;
    message: string;
    details?: Record<string, any>;
    action_required?: boolean;
  };
}
```

**Example**:
```json
{
  "type": "system_alert",
  "event_id": "evt_006",
  "timestamp": "2025-10-19T14:32:00.000Z",
  "alert": {
    "level": "warning",
    "category": "risk_threshold",
    "message": "Portfolio exposure approaching limit (85%)",
    "details": {
      "current_exposure": 8500,
      "max_exposure": 10000,
      "utilization": 0.85
    },
    "action_required": false
  }
}
```

### 7. Pong (Heartbeat Response)

```typescript
interface PongMessage {
  type: "pong";
  timestamp: string;
  latency_ms: number;
}
```

**Example**:
```json
{
  "type": "pong",
  "timestamp": "2025-10-19T14:30:30.050Z",
  "latency_ms": 50
}
```

### 8. Error Response

```typescript
interface ErrorMessage {
  type: "error";
  error_id: string;
  timestamp: string;
  error: {
    code: string;
    message: string;
    details?: Record<string, any>;
    recoverable: boolean;
  };
  related_message_id?: string;
}
```

**Example**:
```json
{
  "type": "error",
  "error_id": "err_001",
  "timestamp": "2025-10-19T14:32:30.000Z",
  "error": {
    "code": "FORCE_TRADE_REJECTED",
    "message": "Trade amount exceeds maximum allowed limit",
    "details": {
      "requested_amount": 10000,
      "max_allowed": 5000
    },
    "recoverable": true
  },
  "related_message_id": "msg_004"
}
```

### 9. State Snapshot Response

```typescript
interface StateSnapshotMessage {
  type: "state_snapshot";
  message_id: string;
  timestamp: string;
  snapshot: {
    agents: Array<{
      agent_id: string;
      name: string;
      state: AgentState;
      last_execution: string;
      performance_metrics?: {
        total_executions: number;
        success_rate: number;
        avg_execution_time_ms: number;
      };
    }>;
    strategy: {
      current: string;
      params: Record<string, any>;
      performance: {
        win_rate: number;
        total_trades: number;
        avg_profit: number;
      };
    };
    portfolio?: {
      total_value_usd: number;
      positions: Array<{
        token: string;
        amount: number;
        value_usd: number;
      }>;
    };
    pending_trades?: Array<{
      trade_id: string;
      status: string;
      action: string;
      created_at: string;
    }>;
  };
}
```

## Backend Implementation

### FastAPI WebSocket Handler

```python
from fastapi import WebSocket, WebSocketDisconnect, HTTPException
from typing import Dict, Set
import asyncio
import json
from datetime import datetime

class ConnectionManager:
    """Manage WebSocket connections"""

    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: str):
        """Accept new WebSocket connection"""
        await websocket.accept()

        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()

        self.active_connections[user_id].add(websocket)

        # Send connection acknowledgment
        await self.send_personal_message(
            websocket,
            {
                "type": "connection_ack",
                "timestamp": datetime.utcnow().isoformat(),
                "connection_id": id(websocket),
                "session_id": f"sess_{user_id}_{int(datetime.utcnow().timestamp())}",
                "server_time": datetime.utcnow().isoformat(),
                "initial_state": await self.get_initial_state(user_id)
            }
        )

    def disconnect(self, websocket: WebSocket, user_id: str):
        """Remove WebSocket connection"""
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

    async def send_personal_message(self, websocket: WebSocket, message: dict):
        """Send message to specific websocket"""
        await websocket.send_json(message)

    async def broadcast_to_user(self, user_id: str, message: dict):
        """Broadcast message to all user's connections"""
        if user_id in self.active_connections:
            disconnected = set()
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    disconnected.add(connection)

            # Clean up disconnected clients
            self.active_connections[user_id] -= disconnected

    async def get_initial_state(self, user_id: str) -> dict:
        """Get initial state for new connection"""
        # Implement logic to fetch current system state
        return {
            "agents": [],
            "active_strategy": "dca",
            "system_status": "operational"
        }


# Global connection manager
manager = ConnectionManager()


@app.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str,
    user_id: str
):
    """WebSocket endpoint for real-time updates"""

    # Validate token
    try:
        # Verify JWT token
        # verify_token(token)
        pass
    except Exception as e:
        await websocket.close(code=1008, reason="Invalid token")
        return

    # Connect
    await manager.connect(websocket, user_id)

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()
            message_type = data.get("type")

            # Handle different message types
            if message_type == "ping":
                await manager.send_personal_message(
                    websocket,
                    {
                        "type": "pong",
                        "timestamp": datetime.utcnow().isoformat(),
                        "latency_ms": 0  # Calculate actual latency
                    }
                )

            elif message_type == "subscribe":
                # Handle subscription
                await handle_subscribe(websocket, user_id, data)

            elif message_type == "request_state":
                # Handle state request
                snapshot = await get_state_snapshot(user_id, data)
                await manager.send_personal_message(websocket, snapshot)

            elif message_type == "force_trade":
                # Handle force trade
                await handle_force_trade(websocket, user_id, data)

    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
```

### Event Broadcasting

```python
from src.agents.communication import event_bus

async def broadcast_agent_event(event_type: str, event_data: dict, user_id: str):
    """Broadcast agent event to WebSocket clients"""

    message = {
        "type": event_type,
        "event_id": generate_event_id(),
        "timestamp": datetime.utcnow().isoformat(),
        **event_data
    }

    await manager.broadcast_to_user(user_id, message)


# Subscribe to event bus
event_bus.subscribe("agent_state_change", lambda event: broadcast_agent_event(
    "agent_state_change",
    event,
    event["user_id"]
))

event_bus.subscribe("agent_thought", lambda event: broadcast_agent_event(
    "agent_thought",
    event,
    event["user_id"]
))

event_bus.subscribe("trade_execution", lambda event: broadcast_agent_event(
    "trade_execution",
    event,
    event["user_id"]
))
```

## Frontend Implementation

### React WebSocket Hook

```typescript
import { useEffect, useRef, useState, useCallback } from 'react';

interface UseWebSocketOptions {
  url: string;
  token: string;
  userId: string;
  onMessage?: (event: any) => void;
  onConnect?: () => void;
  onDisconnect?: () => void;
  onError?: (error: Event) => void;
  reconnectInterval?: number;
}

export function useWebSocket(options: UseWebSocketOptions) {
  const {
    url,
    token,
    userId,
    onMessage,
    onConnect,
    onDisconnect,
    onError,
    reconnectInterval = 3000
  } = options;

  const wsRef = useRef<WebSocket | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [connectionStatus, setConnectionStatus] = useState<'connecting' | 'connected' | 'disconnected'>('disconnected');
  const reconnectTimeoutRef = useRef<NodeJS.Timeout>();

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    setConnectionStatus('connecting');

    const ws = new WebSocket(`${url}?token=${token}&user_id=${userId}`);

    ws.onopen = () => {
      console.log('WebSocket connected');
      setIsConnected(true);
      setConnectionStatus('connected');
      onConnect?.();

      // Start heartbeat
      const heartbeat = setInterval(() => {
        if (ws.readyState === WebSocket.OPEN) {
          ws.send(JSON.stringify({
            type: 'ping',
            timestamp: new Date().toISOString()
          }));
        }
      }, 30000);

      ws.addEventListener('close', () => clearInterval(heartbeat));
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        onMessage?.(data);
      } catch (error) {
        console.error('Failed to parse WebSocket message:', error);
      }
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      onError?.(error);
    };

    ws.onclose = () => {
      console.log('WebSocket disconnected');
      setIsConnected(false);
      setConnectionStatus('disconnected');
      onDisconnect?.();

      // Attempt reconnection
      reconnectTimeoutRef.current = setTimeout(() => {
        console.log('Attempting to reconnect...');
        connect();
      }, reconnectInterval);
    };

    wsRef.current = ws;
  }, [url, token, userId, onMessage, onConnect, onDisconnect, onError, reconnectInterval]);

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
    }
    wsRef.current?.close();
    wsRef.current = null;
  }, []);

  const send = useCallback((message: any) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message));
    } else {
      console.warn('WebSocket is not connected');
    }
  }, []);

  useEffect(() => {
    connect();
    return () => disconnect();
  }, [connect, disconnect]);

  return {
    isConnected,
    connectionStatus,
    send,
    disconnect,
    reconnect: connect
  };
}
```

### Usage Example

```typescript
import { useWebSocket } from './hooks/useWebSocket';
import { useState } from 'react';

function AgentDashboard() {
  const [agentStates, setAgentStates] = useState<Record<string, any>>({});
  const [events, setEvents] = useState<any[]>([]);

  const { isConnected, send } = useWebSocket({
    url: 'wss://api.hyperyield.io/ws',
    token: 'your-jwt-token',
    userId: 'user_123',
    onMessage: (event) => {
      // Handle different event types
      switch (event.type) {
        case 'connection_ack':
          console.log('Connected to WebSocket');
          // Subscribe to events
          send({
            type: 'subscribe',
            message_id: 'sub_001',
            subscriptions: {
              events: ['agent_state_change', 'agent_thought', 'trade_execution']
            }
          });
          break;

        case 'agent_state_change':
          setAgentStates(prev => ({
            ...prev,
            [event.agent.agent_id]: event.agent.state.current
          }));
          break;

        case 'agent_thought':
        case 'agent_decision':
        case 'trade_execution':
          setEvents(prev => [event, ...prev].slice(0, 100)); // Keep last 100 events
          break;
      }
    },
    onConnect: () => console.log('WebSocket connected'),
    onDisconnect: () => console.log('WebSocket disconnected')
  });

  return (
    <div>
      <h1>Agent Dashboard</h1>
      <div>Status: {isConnected ? 'Connected' : 'Disconnected'}</div>
      {/* Render agent states and events */}
    </div>
  );
}
```

## Performance Optimizations

1. **Message Compression**: Use gzip compression for large payloads
2. **Event Batching**: Batch multiple events into single WebSocket message
3. **Selective Updates**: Only send changed fields, not full state
4. **Connection Pooling**: Reuse connections when possible
5. **Rate Limiting**: Limit message rate to prevent overwhelming clients

## Security

1. **Authentication**: Validate JWT tokens on connection
2. **Authorization**: Check user permissions before sending sensitive data
3. **Rate Limiting**: Limit connection attempts and message rates
4. **Input Validation**: Validate all client messages
5. **TLS/SSL**: Use secure WebSocket (wss://) in production

## Monitoring

Track these metrics:
- Active WebSocket connections
- Message throughput (messages/second)
- Average latency
- Connection failures
- Message delivery failures

## Testing

```python
import pytest
from fastapi.testclient import TestClient

def test_websocket_connection(test_client: TestClient):
    """Test WebSocket connection establishment"""
    with test_client.websocket_connect("/ws?token=test&user_id=test") as websocket:
        # Receive connection ack
        data = websocket.receive_json()
        assert data["type"] == "connection_ack"

        # Send ping
        websocket.send_json({"type": "ping", "timestamp": "2025-10-19T14:00:00Z"})

        # Receive pong
        data = websocket.receive_json()
        assert data["type"] == "pong"
```
