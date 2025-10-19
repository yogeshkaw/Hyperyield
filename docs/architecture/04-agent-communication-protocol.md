# Agent Communication Protocol

## Overview

This document defines the communication protocol between agents in the HyperYield multi-agent trading system. The protocol ensures consistent, observable, and traceable communication between all system components.

## Protocol Design Principles

1. **Transparency**: Every agent action and thought process is visible
2. **Traceability**: All communications can be traced back to their origin
3. **Real-time**: State changes are communicated immediately
4. **Structured**: Messages follow consistent schemas
5. **Event-Driven**: Asynchronous communication via event bus

## Message Types

### 1. Agent State Change Events

Emitted when an agent transitions between states.

**Schema**:
```typescript
interface AgentStateChangeEvent {
  event_type: "agent_state_change";
  timestamp: string;  // ISO 8601
  agent_id: string;   // e.g., "market_analysis_agent_1"
  agent_name: string; // e.g., "market_analysis"
  user_id: string;

  state: {
    previous: AgentExecutionState;
    current: AgentExecutionState;
    duration_ms: number; // Time spent in previous state
  };

  context?: {
    workflow_id: string;
    trace_id: string;
  };
}

enum AgentExecutionState {
  IDLE = "idle",
  THINKING = "thinking",
  ANALYZING = "analyzing",
  DECIDING = "deciding",
  EXECUTING = "executing",
  WAITING_CONFIRMATION = "waiting_confirmation",
  COMPLETED = "completed",
  ERROR = "error"
}
```

**Example**:
```json
{
  "event_type": "agent_state_change",
  "timestamp": "2025-10-19T14:23:45.123Z",
  "agent_id": "market_analysis_agent_1",
  "agent_name": "market_analysis",
  "user_id": "user_123",
  "state": {
    "previous": "thinking",
    "current": "analyzing",
    "duration_ms": 450
  },
  "context": {
    "workflow_id": "wf_abc123",
    "trace_id": "trace_xyz789"
  }
}
```

### 2. Agent Thought Process Events

Emitted to show what the agent is thinking about.

**Schema**:
```typescript
interface AgentThoughtEvent {
  event_type: "agent_thought";
  timestamp: string;
  agent_id: string;
  agent_name: string;
  user_id: string;

  thought: {
    category: ThoughtCategory;
    content: string;
    confidence?: number; // 0-1
    data?: Record<string, any>; // Supporting data
  };

  context: {
    workflow_id: string;
    trace_id: string;
  };
}

enum ThoughtCategory {
  OBSERVATION = "observation",
  ANALYSIS = "analysis",
  REASONING = "reasoning",
  DECISION = "decision",
  PLANNING = "planning",
  WARNING = "warning"
}
```

**Example**:
```json
{
  "event_type": "agent_thought",
  "timestamp": "2025-10-19T14:23:45.500Z",
  "agent_id": "market_analysis_agent_1",
  "agent_name": "market_analysis",
  "user_id": "user_123",
  "thought": {
    "category": "analysis",
    "content": "Detected high volatility in EGLD/USDC pair (32% increase in last hour)",
    "confidence": 0.92,
    "data": {
      "pair": "EGLD/USDC",
      "volatility_index": 32.5,
      "timeframe": "1h",
      "current_price": 45.23
    }
  },
  "context": {
    "workflow_id": "wf_abc123",
    "trace_id": "trace_xyz789"
  }
}
```

### 3. Agent Decision Events

Emitted when an agent makes a decision.

**Schema**:
```typescript
interface AgentDecisionEvent {
  event_type: "agent_decision";
  timestamp: string;
  agent_id: string;
  agent_name: string;
  user_id: string;

  decision: {
    type: DecisionType;
    action: string;
    rationale: string;
    confidence: number; // 0-1
    alternatives_considered?: Array<{
      action: string;
      score: number;
      rejected_reason: string;
    }>;
    data: Record<string, any>;
  };

  context: {
    workflow_id: string;
    trace_id: string;
  };
}

enum DecisionType {
  OPPORTUNITY_IDENTIFIED = "opportunity_identified",
  TRADE_PROPOSED = "trade_proposed",
  TRADE_APPROVED = "trade_approved",
  TRADE_REJECTED = "trade_rejected",
  STRATEGY_SWITCH = "strategy_switch",
  RISK_ALERT = "risk_alert"
}
```

**Example**:
```json
{
  "event_type": "agent_decision",
  "timestamp": "2025-10-19T14:23:46.200Z",
  "agent_id": "strategy_agent_1",
  "agent_name": "strategy",
  "user_id": "user_123",
  "decision": {
    "type": "trade_proposed",
    "action": "swap_usdc_to_egld",
    "rationale": "DCA interval reached and price is within acceptable range",
    "confidence": 0.87,
    "alternatives_considered": [
      {
        "action": "wait_for_lower_price",
        "score": 0.43,
        "rejected_reason": "DCA strategy prioritizes time consistency over price timing"
      }
    ],
    "data": {
      "from_token": "USDC",
      "to_token": "EGLD",
      "amount": 100,
      "expected_output": 2.21,
      "dex": "xExchange",
      "estimated_gas": 0.001
    }
  },
  "context": {
    "workflow_id": "wf_abc123",
    "trace_id": "trace_xyz789"
  }
}
```

### 4. Agent Communication Events

Messages exchanged between agents.

**Schema**:
```typescript
interface AgentCommunicationEvent {
  event_type: "agent_communication";
  timestamp: string;
  from_agent: string;
  to_agent: string;
  user_id: string;

  message: {
    message_type: CommunicationType;
    content: string;
    data?: Record<string, any>;
    priority: MessagePriority;
  };

  context: {
    workflow_id: string;
    trace_id: string;
  };
}

enum CommunicationType {
  HANDOFF = "handoff",
  REQUEST = "request",
  RESPONSE = "response",
  NOTIFICATION = "notification",
  ALERT = "alert"
}

enum MessagePriority {
  LOW = "low",
  NORMAL = "normal",
  HIGH = "high",
  CRITICAL = "critical"
}
```

**Example**:
```json
{
  "event_type": "agent_communication",
  "timestamp": "2025-10-19T14:23:47.000Z",
  "from_agent": "strategy_agent_1",
  "to_agent": "risk_management_agent_1",
  "user_id": "user_123",
  "message": {
    "message_type": "handoff",
    "content": "Proposed DCA trade for risk validation",
    "data": {
      "proposed_trades": [
        {
          "action": "swap",
          "from_token": "USDC",
          "to_token": "EGLD",
          "amount": 100
        }
      ]
    },
    "priority": "normal"
  },
  "context": {
    "workflow_id": "wf_abc123",
    "trace_id": "trace_xyz789"
  }
}
```

### 5. Strategy Change Events

Emitted when the system switches trading strategies.

**Schema**:
```typescript
interface StrategyChangeEvent {
  event_type: "strategy_change";
  timestamp: string;
  user_id: string;

  strategy: {
    previous: string;
    current: string;
    reason: string;
    trigger: StrategyChangeTrigger;
    confidence: number; // 0-1
  };

  market_conditions: {
    volatility_index: number;
    liquidity_usd: number;
    trend: "bullish" | "bearish" | "sideways";
    sentiment: string;
  };

  performance_comparison: {
    previous_strategy_metrics: {
      win_rate: number;
      avg_profit: number;
      sharpe_ratio: number;
    };
    expected_new_strategy_metrics: {
      estimated_win_rate: number;
      estimated_profit: number;
      confidence: number;
    };
  };

  context: {
    workflow_id: string;
    trace_id: string;
  };
}

enum StrategyChangeTrigger {
  MARKET_CONDITION = "market_condition",
  PERFORMANCE_BASED = "performance_based",
  RISK_THRESHOLD = "risk_threshold",
  USER_OVERRIDE = "user_override",
  SCHEDULED = "scheduled"
}
```

**Example**:
```json
{
  "event_type": "strategy_change",
  "timestamp": "2025-10-19T14:25:00.000Z",
  "user_id": "user_123",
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
  },
  "performance_comparison": {
    "previous_strategy_metrics": {
      "win_rate": 0.65,
      "avg_profit": 0.025,
      "sharpe_ratio": 1.2
    },
    "expected_new_strategy_metrics": {
      "estimated_win_rate": 0.78,
      "estimated_profit": 0.035,
      "confidence": 0.85
    }
  },
  "context": {
    "workflow_id": "wf_abc123",
    "trace_id": "trace_xyz789"
  }
}
```

### 6. Trade Execution Events

Emitted during trade execution lifecycle.

**Schema**:
```typescript
interface TradeExecutionEvent {
  event_type: "trade_execution";
  timestamp: string;
  user_id: string;
  trade_id: string;

  execution: {
    status: TradeExecutionStatus;
    stage: ExecutionStage;
    details: Record<string, any>;
    error?: string;
  };

  trade_data: {
    action: string;
    from_token: string;
    to_token: string;
    amount: number;
    expected_output?: number;
    actual_output?: number;
    slippage?: number;
  };

  blockchain: {
    tx_hash?: string;
    block_height?: number;
    gas_used?: number;
    execution_time_ms?: number;
  };

  context: {
    workflow_id: string;
    trace_id: string;
  };
}

enum TradeExecutionStatus {
  PENDING = "pending",
  SUBMITTED = "submitted",
  CONFIRMING = "confirming",
  SUCCESS = "success",
  FAILED = "failed",
  CANCELLED = "cancelled"
}

enum ExecutionStage {
  VALIDATION = "validation",
  SIGNING = "signing",
  BROADCASTING = "broadcasting",
  MONITORING = "monitoring",
  CONFIRMED = "confirmed"
}
```

**Example**:
```json
{
  "event_type": "trade_execution",
  "timestamp": "2025-10-19T14:25:30.500Z",
  "user_id": "user_123",
  "trade_id": "trade_xyz123",
  "execution": {
    "status": "success",
    "stage": "confirmed",
    "details": {
      "confirmation_time_ms": 6200,
      "retries": 0
    }
  },
  "trade_data": {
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
  },
  "context": {
    "workflow_id": "wf_abc123",
    "trace_id": "trace_xyz789"
  }
}
```

## Event Bus Architecture

### Event Publishing

```python
from typing import Dict, Any
import asyncio
from datetime import datetime

class EventBus:
    """Central event bus for agent communication"""

    def __init__(self):
        self.subscribers: Dict[str, list] = {}
        self.event_history: list = []

    async def publish(
        self,
        event_type: str,
        event_data: Dict[str, Any],
        user_id: str
    ):
        """Publish event to all subscribers"""
        event = {
            **event_data,
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": user_id
        }

        # Store in history
        self.event_history.append(event)

        # Notify subscribers
        if event_type in self.subscribers:
            tasks = [
                subscriber(event)
                for subscriber in self.subscribers[event_type]
            ]
            await asyncio.gather(*tasks)

    def subscribe(self, event_type: str, callback):
        """Subscribe to specific event type"""
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(callback)

# Global event bus instance
event_bus = EventBus()
```

### Agent Integration

```python
from typing import Dict, Any
import structlog

logger = structlog.get_logger()

class ObservableAgent:
    """Base class for observable agents"""

    def __init__(self, name: str, agent_id: str):
        self.name = name
        self.agent_id = agent_id
        self.current_state = AgentExecutionState.IDLE

    async def emit_state_change(
        self,
        new_state: AgentExecutionState,
        user_id: str,
        context: Dict[str, Any]
    ):
        """Emit state change event"""
        await event_bus.publish(
            "agent_state_change",
            {
                "agent_id": self.agent_id,
                "agent_name": self.name,
                "state": {
                    "previous": self.current_state,
                    "current": new_state,
                    "duration_ms": 0  # Calculate actual duration
                },
                "context": context
            },
            user_id
        )
        self.current_state = new_state

    async def emit_thought(
        self,
        category: ThoughtCategory,
        content: str,
        user_id: str,
        context: Dict[str, Any],
        confidence: float = None,
        data: Dict[str, Any] = None
    ):
        """Emit thought process event"""
        await event_bus.publish(
            "agent_thought",
            {
                "agent_id": self.agent_id,
                "agent_name": self.name,
                "thought": {
                    "category": category,
                    "content": content,
                    "confidence": confidence,
                    "data": data
                },
                "context": context
            },
            user_id
        )

    async def emit_decision(
        self,
        decision_type: DecisionType,
        action: str,
        rationale: str,
        confidence: float,
        user_id: str,
        context: Dict[str, Any],
        data: Dict[str, Any],
        alternatives: list = None
    ):
        """Emit decision event"""
        await event_bus.publish(
            "agent_decision",
            {
                "agent_id": self.agent_id,
                "agent_name": self.name,
                "decision": {
                    "type": decision_type,
                    "action": action,
                    "rationale": rationale,
                    "confidence": confidence,
                    "alternatives_considered": alternatives or [],
                    "data": data
                },
                "context": context
            },
            user_id
        )
```

## Communication Patterns

### 1. Agent-to-Agent Handoff

```python
async def handoff_to_next_agent(
    from_agent: ObservableAgent,
    to_agent: ObservableAgent,
    state: AgentState
):
    """Handoff workflow state to next agent"""

    # Emit communication event
    await event_bus.publish(
        "agent_communication",
        {
            "from_agent": from_agent.agent_id,
            "to_agent": to_agent.agent_id,
            "message": {
                "message_type": "handoff",
                "content": f"Transferring control from {from_agent.name} to {to_agent.name}",
                "data": {"state_keys": list(state.keys())},
                "priority": "normal"
            },
            "context": {
                "workflow_id": state.get("workflow_id"),
                "trace_id": state.get("trace_id")
            }
        },
        state["user_id"]
    )

    # Update current agent in state
    state["current_agent"] = to_agent.name
```

### 2. Broadcast Pattern

```python
async def broadcast_strategy_change(
    user_id: str,
    old_strategy: str,
    new_strategy: str,
    reason: str,
    market_conditions: Dict[str, Any]
):
    """Broadcast strategy change to all interested parties"""

    await event_bus.publish(
        "strategy_change",
        {
            "strategy": {
                "previous": old_strategy,
                "current": new_strategy,
                "reason": reason,
                "trigger": "market_condition",
                "confidence": 0.85
            },
            "market_conditions": market_conditions,
            "context": {
                "workflow_id": generate_workflow_id(),
                "trace_id": generate_trace_id()
            }
        },
        user_id
    )
```

## Error Handling

### Error Event Schema

```typescript
interface AgentErrorEvent {
  event_type: "agent_error";
  timestamp: string;
  agent_id: string;
  agent_name: string;
  user_id: string;

  error: {
    code: string;
    message: string;
    details: Record<string, any>;
    stack_trace?: string;
    recoverable: boolean;
    retry_count: number;
  };

  context: {
    workflow_id: string;
    trace_id: string;
    state_snapshot?: Record<string, any>;
  };
}
```

## Performance Considerations

1. **Event Batching**: Group multiple related events into batches for efficiency
2. **Compression**: Compress large event payloads
3. **Filtering**: Allow clients to subscribe to specific event types only
4. **Rate Limiting**: Limit event emission rate to prevent overwhelming clients
5. **Buffering**: Buffer events during temporary disconnections

## Testing

### Unit Test Example

```python
import pytest
from unittest.mock import AsyncMock

@pytest.mark.asyncio
async def test_agent_emits_state_change():
    """Test agent emits state change events"""

    # Setup
    agent = ObservableAgent("test_agent", "agent_1")
    event_bus.subscribers["agent_state_change"] = [AsyncMock()]

    # Execute
    await agent.emit_state_change(
        AgentExecutionState.THINKING,
        "user_123",
        {"workflow_id": "wf_1"}
    )

    # Verify
    assert event_bus.subscribers["agent_state_change"][0].called
    assert agent.current_state == AgentExecutionState.THINKING
```

## Security Considerations

1. **Authentication**: Verify user_id before emitting events
2. **Authorization**: Check permissions before sending sensitive data
3. **Data Sanitization**: Remove sensitive information from events
4. **Rate Limiting**: Prevent event spam attacks
5. **Audit Logging**: Log all critical events for compliance

## Next Steps

1. Implement event bus in backend
2. Integrate event emission into existing agents
3. Create WebSocket handlers for event broadcasting
4. Build frontend listeners for real-time updates
5. Add event persistence for replay/debugging
