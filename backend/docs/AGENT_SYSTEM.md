# Multi-Agent Trading System - Visibility & Control

This document describes the comprehensive backend components for multi-agent trading system with full visibility and control features.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend Client                           │
└──────────────────────┬──────────────────────────────────────────┘
                       │
                       │ WebSocket + REST API
                       │
┌──────────────────────▼──────────────────────────────────────────┐
│                     API Layer (FastAPI)                          │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐   │
│  │ Force Trade    │  │ Agent Control  │  │ WebSocket      │   │
│  │ Endpoint       │  │ Endpoints      │  │ Manager        │   │
│  └────────────────┘  └────────────────┘  └────────────────┘   │
└──────────────────────┬──────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────────┐
│                   Service Layer                                  │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐   │
│  │ Agent          │  │ Strategy       │  │ Agent Status   │   │
│  │ Orchestrator   │  │ Switcher       │  │ Tracker        │   │
│  └────────────────┘  └────────────────┘  └────────────────┘   │
└──────────────────────┬──────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────────┐
│                    Agent Workflow                                │
│  ┌────────────┐ ┌──────────┐ ┌────────┐ ┌──────────────────┐  │
│  │ Market     │→│ Strategy │→│ Risk   │→│ Execution        │  │
│  │ Analysis   │ │ Planning │ │ Mgmt   │ │                  │  │
│  └────────────┘ └──────────┘ └────────┘ └──────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Components

### 1. Agent Status Tracker (`src/services/agent_status.py`)

Tracks all agent activities, thinking/reasoning, and performance metrics.

**Features:**
- Real-time activity logging for all 4 agents
- Agent thinking/reasoning capture
- Performance metrics tracking
- Historical activity storage
- Status queries and analytics

**Key Classes:**
```python
class AgentStatusTracker:
    def register_session(session_id, user_id, strategy, metadata)
    def log_activity(session_id, agent_type, activity_type, message, data)
    def log_thinking(session_id, agent_type, thought, reasoning)
    def log_decision(session_id, agent_type, decision, decision_data)
    def log_error(session_id, agent_type, error, error_data)
    def get_session_activities(session_id, filters, limit)
    def get_agent_status(session_id, agent_type)
    def get_session_summary(session_id)
```

**Usage:**
```python
from src.services.agent_status import agent_status_tracker, AgentType, ActivityType

# Register session
agent_status_tracker.register_session(
    session_id="session-123",
    user_id="user-456",
    strategy="arbitrage"
)

# Log agent thinking
agent_status_tracker.log_thinking(
    session_id="session-123",
    agent_type=AgentType.MARKET_ANALYSIS,
    thought="Analyzing volatility patterns",
    reasoning={"volatility": 25.3, "trend": "upward"}
)

# Get activities
activities = agent_status_tracker.get_session_activities(
    session_id="session-123",
    agent_type=AgentType.STRATEGY,
    limit=50
)
```

### 2. Agent Orchestrator (`src/services/agent_orchestrator.py`)

Coordinates multiple agents, broadcasts status in real-time, and manages agent lifecycle.

**Features:**
- Coordinate 4 agents (market analysis, strategy, risk, execution)
- Broadcast agent status/thinking via events
- Manage agent lifecycle and state
- Handle strategy switching logic
- Event emitter for WebSocket broadcasting
- Performance metrics tracking

**Key Classes:**
```python
class AgentOrchestrator:
    def execute_workflow(session_id, user_id, permissions, strategy, ...)
    def add_event_listener(event_type, callback)
    def switch_strategy(session_id, new_strategy, reason, new_params)
    def get_active_sessions()
    def get_workflow_state(session_id)
    def get_agent_metrics()
```

**Event System:**
```python
from src.services.agent_orchestrator import agent_orchestrator, OrchestratorEvent

# Add event listener
async def on_agent_thinking(event_data):
    await websocket_broadcast(event_data)

agent_orchestrator.add_event_listener(
    OrchestratorEvent.AGENT_THINKING,
    on_agent_thinking
)

# Execute workflow
result = await agent_orchestrator.execute_workflow(
    session_id="session-123",
    user_id="user-456",
    wallet_address="erd1...",
    permission_id="perm-789",
    permissions={"max_trade_size": 1000},
    strategy="grid",
    strategy_params={"grid_levels": 10}
)
```

**Events:**
- `PHASE_STARTED` - Agent phase started
- `PHASE_COMPLETED` - Agent phase completed
- `AGENT_THINKING` - Agent is thinking/analyzing
- `AGENT_DECISION` - Agent made a decision
- `AGENT_ERROR` - Agent encountered error
- `STRATEGY_SWITCHED` - Strategy was switched
- `WORKFLOW_COMPLETE` - Workflow completed
- `WORKFLOW_ERROR` - Workflow error occurred

### 3. Strategy Switcher (`src/services/strategy_switcher.py`)

Monitors market conditions and evaluates when to switch strategies.

**Features:**
- Monitor market conditions continuously
- Evaluate strategy performance
- Decide when to switch strategies based on:
  - Volatility thresholds
  - Performance metrics (win rate, drawdown, PnL)
  - Risk parameters
  - User constraints
  - Market regime changes
- Log all switching decisions with reasoning
- Track performance by strategy

**Key Classes:**
```python
class StrategySwitcher:
    async def evaluate_strategy_switch(session_id, current_strategy, risk_level)
    def record_trade(session_id, strategy, pnl, volume)
    def record_switch(session_id, old_strategy, new_strategy, trigger, reasoning)
    def get_switch_history(session_id)
```

**Usage:**
```python
from src.services.strategy_switcher import strategy_switcher

# Evaluate if strategy should switch
decision = await strategy_switcher.evaluate_strategy_switch(
    session_id="session-123",
    current_strategy="dca",
    risk_level="medium"
)

if decision.should_switch:
    print(f"Should switch to: {decision.recommended_strategy}")
    print(f"Trigger: {decision.trigger}")
    print(f"Confidence: {decision.confidence}")
    print(f"Reasoning: {decision.reasoning}")

# Record trade performance
strategy_switcher.record_trade(
    session_id="session-123",
    strategy="arbitrage",
    pnl=25.50,
    volume=500.00
)
```

**Strategy Evaluation Criteria:**

1. **Volatility Check**
   - Each strategy has optimal volatility range
   - DCA: 0-30%
   - Grid: 10-50%
   - Arbitrage: 15-70%
   - Yield Optimizer: 0-40%

2. **Performance Check**
   - Minimum win rate: 40%
   - Maximum drawdown: 10%
   - Minimum trades before evaluation: 5

3. **Market Regime Check**
   - Stable → DCA, Yield Optimizer
   - Trending Up → Grid, Arbitrage
   - Trending Down → DCA, Grid
   - Volatile → Grid, Arbitrage
   - Crisis → Yield Optimizer

### 4. WebSocket Manager Enhancements (`src/services/websocket_manager.py`)

Enhanced with agent-specific broadcasting methods.

**New Methods:**
```python
async def broadcast_agent_thinking(session_id, agent_type, thought, data)
async def broadcast_agent_decision(session_id, agent_type, decision, data)
async def broadcast_trade_notification(session_id, trade_data)
async def broadcast_strategy_switch(session_id, old_strategy, new_strategy, reason)
```

**WebSocket Message Types:**
```javascript
// Agent thinking
{
  "type": "agent_thinking",
  "session_id": "session-123",
  "agent_type": "market_analysis",
  "thought": "Analyzing market volatility...",
  "data": {"volatility": 25.3},
  "timestamp": "2025-10-19T12:00:00Z"
}

// Agent decision
{
  "type": "agent_decision",
  "session_id": "session-123",
  "agent_type": "strategy",
  "decision": "Proposed 3 arbitrage trades",
  "data": {"trades_count": 3},
  "timestamp": "2025-10-19T12:00:05Z"
}

// Trade notification
{
  "type": "trade_notification",
  "session_id": "session-123",
  "trade": {
    "tx_hash": "0x...",
    "amount": 100,
    "status": "success"
  },
  "timestamp": "2025-10-19T12:00:10Z"
}

// Strategy switch
{
  "type": "strategy_switch",
  "session_id": "session-123",
  "old_strategy": "dca",
  "new_strategy": "arbitrage",
  "reason": "High volatility detected",
  "timestamp": "2025-10-19T12:00:15Z"
}
```

### 5. Force Trade Endpoint (`src/api/force_trade.py`)

POST endpoint for manual trade execution with comprehensive validation.

**Endpoint:** `POST /api/force-trade`

**Features:**
- Manual trade execution
- Permission/VC validation
- Rate limiting (10 trades/hour)
- Safety checks:
  - Max trade size validation
  - Allowed tokens validation
  - Slippage validation
- Optional risk validation
- Real-time notifications via WebSocket

**Request:**
```json
{
  "session_id": "session-123",
  "user_id": "user-456",
  "permission_id": "perm-789",
  "action": "swap",
  "from_token": "EGLD-000000",
  "to_token": "USDC-c76f1f",
  "amount": 10.0,
  "max_slippage": 0.5,
  "min_output": 35.0,
  "bypass_risk_check": false
}
```

**Response:**
```json
{
  "success": true,
  "trade_id": "0x123abc...",
  "status": "executed",
  "message": "Trade executed successfully",
  "tx_hash": "0x123abc...",
  "actual_output": 35.25,
  "slippage": 0.3,
  "execution_time": 2.5,
  "gas_used": 5000000,
  "risk_score": 0.45,
  "validation_warnings": [],
  "trade_details": {...},
  "timestamp": "2025-10-19T12:00:00Z"
}
```

**Rate Limit Check:**
```
GET /api/force-trade/rate-limit/{user_id}
```

### 6. Agent Control Endpoints (`src/api/agent_control.py`)

Comprehensive API for agent monitoring and control.

#### Get Session Status
```
GET /api/agent-control/sessions/{session_id}/status
```

Returns comprehensive session status including all agents, activities, and workflow state.

#### Get Session Activities
```
GET /api/agent-control/sessions/{session_id}/activities?agent_type=market_analysis&activity_type=thinking&limit=100
```

Get filtered activities for a session.

#### Get Agent Thinking
```
GET /api/agent-control/sessions/{session_id}/thinking?limit=10
```

Get recent agent thinking/reasoning.

#### Get Agent Status
```
GET /api/agent-control/sessions/{session_id}/agent/{agent_type}
```

Get status for a specific agent (market_analysis, strategy, risk_management, execution).

#### Switch Strategy
```
POST /api/agent-control/sessions/{session_id}/strategy/switch
```

Manually switch trading strategy.

**Request:**
```json
{
  "session_id": "session-123",
  "new_strategy": "arbitrage",
  "reason": "High volatility detected",
  "new_params": {
    "min_profit_percent": 1.5
  }
}
```

#### Evaluate Strategy Switch
```
POST /api/agent-control/sessions/{session_id}/strategy/evaluate
```

Evaluate if strategy should be switched based on AI and market conditions.

**Request:**
```json
{
  "session_id": "session-123",
  "current_strategy": "dca",
  "risk_level": "medium"
}
```

**Response:**
```json
{
  "should_switch": true,
  "current_strategy": "dca",
  "recommended_strategy": "arbitrage",
  "trigger": "volatility_threshold",
  "confidence": 0.85,
  "reasoning": [
    "Current market: volatile, volatility 45.2%",
    "Volatility 45.2% outside optimal range for dca",
    "AI recommends: arbitrage (confidence: 85%)"
  ],
  "metrics": {
    "volatility": 45.2,
    "market_regime": "volatile"
  },
  "timestamp": "2025-10-19T12:00:00Z"
}
```

#### Get Strategy Switch History
```
GET /api/agent-control/sessions/{session_id}/strategy/history
```

Get all strategy switches for a session.

#### Get Active Sessions
```
GET /api/agent-control/sessions/active
```

Get all currently active agent sessions.

#### Get Agent Metrics
```
GET /api/agent-control/metrics/agents
```

Get global agent performance metrics.

#### Record Trade Performance
```
POST /api/agent-control/sessions/{session_id}/record-trade
```

Record trade for performance tracking.

## Integration with Existing Workflow

### Connecting Orchestrator to Agents API

Update `/api/agents.py` to use the orchestrator:

```python
from src.services.agent_orchestrator import agent_orchestrator, OrchestratorEvent
from src.services.websocket_manager import connection_manager

# Add WebSocket event broadcasting
async def broadcast_agent_event(event_data):
    event_type = event_data["event_type"]
    session_id = event_data["session_id"]

    if event_type == "agent_thinking":
        await connection_manager.broadcast_agent_thinking(
            session_id=session_id,
            agent_type=event_data["agent"],
            thought=event_data["thought"],
            data=event_data.get("data")
        )
    # ... handle other event types

# Register event listener
agent_orchestrator.add_event_listener(
    OrchestratorEvent.AGENT_THINKING,
    broadcast_agent_event
)

# Use orchestrator instead of direct workflow
result = await agent_orchestrator.execute_workflow(...)
```

## Testing

### Test Force Trade

```bash
curl -X POST http://localhost:8000/api/force-trade \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "test-session",
    "user_id": "test-user",
    "permission_id": "test-perm",
    "action": "swap",
    "from_token": "EGLD-000000",
    "to_token": "USDC-c76f1f",
    "amount": 1.0,
    "max_slippage": 0.5
  }'
```

### Test Strategy Evaluation

```bash
curl -X POST http://localhost:8000/api/agent-control/sessions/test-session/strategy/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "test-session",
    "current_strategy": "dca",
    "risk_level": "medium"
  }'
```

### Test WebSocket Connection

```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onopen = () => {
  // Subscribe to agent updates
  ws.send(JSON.stringify({
    type: 'subscribe',
    subscription_type: 'agent',
    subscription_id: 'test-session'
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Received:', data);

  switch(data.type) {
    case 'agent_thinking':
      console.log(`Agent ${data.agent_type} thinking: ${data.thought}`);
      break;
    case 'agent_decision':
      console.log(`Agent ${data.agent_type} decided: ${data.decision}`);
      break;
    case 'trade_notification':
      console.log('Trade executed:', data.trade);
      break;
    case 'strategy_switch':
      console.log(`Strategy switched from ${data.old_strategy} to ${data.new_strategy}`);
      break;
  }
};
```

## Performance Considerations

1. **Memory Usage**: Agent status tracker uses bounded deques (max 1000 activities per session)
2. **Rate Limiting**: Force trade endpoint limits to 10 trades/hour per user
3. **Event Broadcasting**: WebSocket broadcasts are async and non-blocking
4. **Metrics Tracking**: Metrics are calculated on-the-fly, consider caching for high traffic

## Security Considerations

1. **Permission Validation**: All trades validated against VC/permissions
2. **Rate Limiting**: Prevents abuse of force trade endpoint
3. **Risk Checks**: Optional but recommended for all manual trades
4. **Token Whitelisting**: Only allowed tokens can be traded
5. **Slippage Limits**: Maximum slippage enforced per permission
6. **Trade Size Limits**: Maximum trade size enforced per permission

## Future Enhancements

1. **Persistent Storage**: Move in-memory stores to Redis/PostgreSQL
2. **Advanced Analytics**: ML-based strategy recommendation
3. **Multi-Agent Collaboration**: Agents negotiating best execution
4. **Backtesting Integration**: Test strategies against historical data
5. **Alert System**: Configurable alerts for specific conditions
6. **A/B Testing**: Test multiple strategies in parallel

## File Locations

```
hyperyield/backend/src/
├── services/
│   ├── agent_status.py           # Agent Status Tracker
│   ├── agent_orchestrator.py     # Agent Orchestrator
│   ├── strategy_switcher.py      # Strategy Switcher
│   └── websocket_manager.py      # Enhanced WebSocket Manager
├── api/
│   ├── force_trade.py            # Force Trade Endpoint
│   └── agent_control.py          # Agent Control Endpoints
└── main.py                        # Updated with new routes
```

## Support

For issues or questions, please check:
- API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health
- WebSocket test: Use the example above

---

**Generated:** 2025-10-19
**Version:** 1.0.0
**Author:** Backend API Developer Agent
