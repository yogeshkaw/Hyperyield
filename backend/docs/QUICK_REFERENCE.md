# Multi-Agent Trading System - Quick Reference

## Quick Start

### 1. Import Components
```python
from src.services.agent_status import agent_status_tracker, AgentType, ActivityType
from src.services.agent_orchestrator import agent_orchestrator, OrchestratorEvent
from src.services.strategy_switcher import strategy_switcher, SwitchTrigger
from src.services.websocket_manager import connection_manager
```

### 2. Track Agent Activity
```python
# Register session
agent_status_tracker.register_session(
    session_id="abc-123",
    user_id="user-456",
    strategy="grid"
)

# Log thinking
agent_status_tracker.log_thinking(
    session_id="abc-123",
    agent_type=AgentType.MARKET_ANALYSIS,
    thought="Analyzing volatility patterns"
)

# Get activities
activities = agent_status_tracker.get_session_activities("abc-123", limit=50)
```

### 3. Execute Orchestrated Workflow
```python
result = await agent_orchestrator.execute_workflow(
    session_id="abc-123",
    user_id="user-456",
    wallet_address="erd1...",
    permission_id="perm-789",
    permissions={"max_trade_size": 1000},
    strategy="arbitrage",
    strategy_params={"min_profit_percent": 1.5}
)
```

### 4. Listen to Events
```python
async def on_agent_thinking(event_data):
    await connection_manager.broadcast_agent_thinking(
        session_id=event_data["session_id"],
        agent_type=event_data["agent"],
        thought=event_data["thought"]
    )

agent_orchestrator.add_event_listener(
    OrchestratorEvent.AGENT_THINKING,
    on_agent_thinking
)
```

### 5. Evaluate Strategy Switch
```python
decision = await strategy_switcher.evaluate_strategy_switch(
    session_id="abc-123",
    current_strategy="dca",
    risk_level="medium"
)

if decision.should_switch:
    await agent_orchestrator.switch_strategy(
        session_id="abc-123",
        new_strategy=decision.recommended_strategy,
        reason=decision.reasoning[0]
    )
```

## API Endpoints Quick Reference

### Agent Status & Monitoring

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/agent-control/sessions/{id}/status` | Get session status |
| GET | `/api/agent-control/sessions/{id}/activities` | Get activities |
| GET | `/api/agent-control/sessions/{id}/thinking` | Get agent thinking |
| GET | `/api/agent-control/sessions/{id}/agent/{type}` | Get agent status |
| GET | `/api/agent-control/sessions/active` | Get active sessions |
| GET | `/api/agent-control/metrics/agents` | Get global metrics |

### Strategy Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/agent-control/sessions/{id}/strategy/switch` | Switch strategy |
| POST | `/api/agent-control/sessions/{id}/strategy/evaluate` | Evaluate switch |
| GET | `/api/agent-control/sessions/{id}/strategy/history` | Get history |
| POST | `/api/agent-control/sessions/{id}/record-trade` | Record trade |

### Force Trade

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/force-trade` | Execute manual trade |
| GET | `/api/force-trade/rate-limit/{user_id}` | Check rate limit |

## WebSocket Messages

### Subscribe to Agent Updates
```javascript
ws.send(JSON.stringify({
  type: 'subscribe',
  subscription_type: 'agent',
  subscription_id: 'session-123'
}));
```

### Message Types
- `agent_thinking` - Agent reasoning
- `agent_decision` - Agent decisions
- `trade_notification` - Trade execution
- `strategy_switch` - Strategy changes
- `market_update` - Market conditions

## Common Patterns

### Full Agent Workflow with Visibility
```python
# 1. Register session
agent_status_tracker.register_session(session_id, user_id, strategy)

# 2. Setup event broadcasting
async def broadcast_events(event_data):
    event_type = event_data["event_type"]
    if event_type == "agent_thinking":
        await connection_manager.broadcast_agent_thinking(
            session_id=event_data["session_id"],
            agent_type=event_data["agent"],
            thought=event_data["thought"]
        )

agent_orchestrator.add_event_listener(
    OrchestratorEvent.AGENT_THINKING,
    broadcast_events
)

# 3. Execute workflow
result = await agent_orchestrator.execute_workflow(...)

# 4. Record performance
for trade in result["executed_trades"]:
    strategy_switcher.record_trade(
        session_id=session_id,
        strategy=strategy,
        pnl=trade["pnl"],
        volume=trade["amount"]
    )

# 5. Evaluate strategy
decision = await strategy_switcher.evaluate_strategy_switch(
    session_id=session_id,
    current_strategy=strategy,
    risk_level="medium"
)
```

### Force Trade with Validation
```python
from src.api.force_trade import ForceTradeRequest

request = ForceTradeRequest(
    session_id="abc-123",
    user_id="user-456",
    permission_id="perm-789",
    action="swap",
    from_token="EGLD-000000",
    to_token="USDC-c76f1f",
    amount=10.0,
    max_slippage=0.5,
    bypass_risk_check=False  # Always use risk check!
)

response = await force_trade(request)
```

## Agent Types

```python
AgentType.MARKET_ANALYSIS    # Market analysis agent
AgentType.STRATEGY            # Strategy planning agent
AgentType.RISK_MANAGEMENT     # Risk validation agent
AgentType.EXECUTION           # Trade execution agent
```

## Activity Types

```python
ActivityType.THINKING    # Agent thinking/reasoning
ActivityType.ACTION      # Agent performing action
ActivityType.DECISION    # Agent made decision
ActivityType.ERROR       # Agent encountered error
ActivityType.INFO        # Informational message
```

## Orchestrator Events

```python
OrchestratorEvent.PHASE_STARTED       # Agent phase started
OrchestratorEvent.PHASE_COMPLETED     # Agent phase completed
OrchestratorEvent.AGENT_THINKING      # Agent thinking
OrchestratorEvent.AGENT_DECISION      # Agent decision
OrchestratorEvent.AGENT_ERROR         # Agent error
OrchestratorEvent.STRATEGY_SWITCHED   # Strategy switched
OrchestratorEvent.WORKFLOW_COMPLETE   # Workflow completed
OrchestratorEvent.WORKFLOW_ERROR      # Workflow error
```

## Strategy Switch Triggers

```python
SwitchTrigger.VOLATILITY_THRESHOLD   # Volatility outside range
SwitchTrigger.POOR_PERFORMANCE       # Low win rate/high drawdown
SwitchTrigger.MARKET_REGIME_CHANGE   # Market regime changed
SwitchTrigger.RISK_LIMIT_EXCEEDED    # Risk limits exceeded
SwitchTrigger.USER_PREFERENCE        # Manual user switch
SwitchTrigger.AI_RECOMMENDATION      # AI-driven switch
```

## Testing Commands

```bash
# Run all integration tests
pytest tests/test_agent_system_integration.py -v

# Run specific test
pytest tests/test_agent_system_integration.py::test_agent_status_tracker -v

# Run with coverage
pytest tests/test_agent_system_integration.py --cov=src/services --cov-report=html

# Test API locally
curl http://localhost:8000/api/agent-control/sessions/active

# Force trade test
curl -X POST http://localhost:8000/api/force-trade \
  -H "Content-Type: application/json" \
  -d @tests/fixtures/force_trade_request.json
```

## Environment Setup

```bash
# Start backend
cd /Users/yogeshkawadkar/Desktop/rave/hyperyield/backend
source .venv/bin/activate
python -m src.main

# Access API docs
open http://localhost:8000/docs

# WebSocket test URL
ws://localhost:8000/ws
```

## Common Issues & Solutions

### Issue: Events not broadcasting
**Solution:** Ensure event listener is registered before workflow execution

### Issue: Rate limit exceeded
**Solution:** Check rate limit status: `GET /api/force-trade/rate-limit/{user_id}`

### Issue: Strategy not switching
**Solution:** Check minimum trades requirement (default: 5 trades)

### Issue: WebSocket disconnecting
**Solution:** Implement reconnection logic with exponential backoff

### Issue: Activities not appearing
**Solution:** Verify session is registered with `agent_status_tracker.register_session()`

## Performance Tips

1. **Batch Activities:** Use single log call instead of multiple
2. **Limit Queries:** Use `limit` parameter to control response size
3. **Cache Results:** Cache frequently accessed data like active sessions
4. **Async Everything:** Use `async/await` for all I/O operations
5. **Close Sessions:** Call `close_session()` when done to free memory

## Security Best Practices

1. ✅ Always validate permissions before trades
2. ✅ Never bypass risk checks in production
3. ✅ Use rate limiting for all manual operations
4. ✅ Validate all user inputs
5. ✅ Log all security-relevant events
6. ✅ Use structured logging for audit trail
7. ✅ Implement proper error handling

## Useful Queries

### Get session health
```python
summary = agent_status_tracker.get_session_summary(session_id)
print(f"Activities: {summary['total_activities']}")
print(f"Errors: {summary['activities_by_type'].get('error', 0)}")
print(f"Duration: {summary['duration_seconds']}s")
```

### Check agent performance
```python
for agent_type in AgentType:
    status = agent_status_tracker.get_agent_status(session_id, agent_type)
    print(f"{agent_type.value}: {status['activities_count']} activities, "
          f"{status['errors_count']} errors")
```

### Monitor strategy performance
```python
history = strategy_switcher.get_switch_history(session_id)
print(f"Total switches: {len(history)}")
for switch in history:
    print(f"{switch['old_strategy']} → {switch['new_strategy']}: "
          f"{switch['trigger']}")
```

## File Locations

```
hyperyield/backend/src/
├── services/
│   ├── agent_status.py           # 450 lines
│   ├── agent_orchestrator.py     # 550 lines
│   ├── strategy_switcher.py      # 600 lines
│   └── websocket_manager.py      # Enhanced
├── api/
│   ├── force_trade.py            # 450 lines
│   └── agent_control.py          # 400 lines
└── main.py                        # Updated

hyperyield/backend/docs/
├── AGENT_SYSTEM.md               # 800 lines
└── IMPLEMENTATION_SUMMARY.md     # Full summary

hyperyield/backend/tests/
└── test_agent_system_integration.py  # 300 lines
```

## Support & Documentation

- **Full Docs:** `/docs/AGENT_SYSTEM.md`
- **Summary:** `/docs/IMPLEMENTATION_SUMMARY.md`
- **API Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

---

**Last Updated:** 2025-10-19
**Quick Reference Version:** 1.0.0
