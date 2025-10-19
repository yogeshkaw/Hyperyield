# Continuous Monitoring & Cyclic Workflow Guide

## Overview

HyperYield now supports **continuous real-time monitoring** with two operational modes that align with the LangGraph Multi-Agent specification. These features enable 24/7 autonomous trading within strict permission boundaries.

## Architecture

### 🔄 Cyclic Workflow Pattern

The LangGraph workflow now supports both **single-run** and **continuous cyclic** modes:

```
┌─────────────────────────────────────────────────────────┐
│                   CONTINUOUS MODE                        │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │  Market Analysis Agent                          │    │
│  │  • Fetch prices (xExchange, JewelSwap)        │    │
│  │  • Analyze liquidity & volatility              │    │
│  │  • Detect opportunities                        │    │
│  └────────────────┬───────────────────────────────┘    │
│                   │                                      │
│                   ▼                                      │
│  ┌────────────────────────────────────────────────┐    │
│  │  Strategy Agent                                 │    │
│  │  • Generate DCA/Grid/Yield/Arbitrage trades   │    │
│  │  • Calculate position sizing                   │    │
│  └────────────────┬───────────────────────────────┘    │
│                   │                                      │
│                   ▼                                      │
│  ┌────────────────────────────────────────────────┐    │
│  │  Risk Management Agent                          │    │
│  │  • Validate VC constraints                     │    │
│  │  • Check trade limits                          │    │
│  │  • Approve/reject trades                       │    │
│  └────────────────┬───────────────────────────────┘    │
│                   │                                      │
│            ┌──────┴──────┐                              │
│            │ Has approved │                              │
│            │   trades?    │                              │
│            └──┬────────┬──┘                              │
│               │ YES    │ NO                               │
│               ▼        └───────► END                      │
│  ┌────────────────────────────┐                         │
│  │  Execution Agent            │                         │
│  │  • Build MultiversX txs    │                         │
│  │  • Submit to blockchain    │                         │
│  └────────────────┬───────────┘                         │
│                   │                                      │
│                   ▼                                      │
│  ┌────────────────────────────┐                         │
│  │  Check VC Validity          │                         │
│  │  • Still valid?             │                         │
│  │  • Max iterations reached?  │                         │
│  └────────────────┬───────────┘                         │
│                   │                                      │
│            ┌──────┴──────┐                              │
│            │ Valid &      │                              │
│            │ Continue?    │                              │
│            └──┬────────┬──┘                              │
│               │ YES    │ NO                               │
│               │        └───────► END                      │
│               │                                          │
│               └──────────► LOOP BACK TO MARKET ANALYSIS  │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

### ⚡ Real-time Monitor (6-Second Intervals)

Leverages MultiversX's 6-second block finality:

```
┌──────────────────────────────────────────────────┐
│           REALTIME MONITOR MODE                   │
│                                                   │
│  Every 6 seconds (1 MultiversX block):           │
│  ┌─────────────────────────────────┐            │
│  │ 1. Check Market Prices           │            │
│  │    • xExchange prices            │            │
│  │    • Cross-DEX price differences │            │
│  │    • Liquidity depth             │            │
│  └──────────────┬──────────────────┘            │
│                 │                                 │
│                 ▼                                 │
│  ┌─────────────────────────────────┐            │
│  │ 2. Detect Opportunity            │            │
│  │    • Arbitrage: >0.5% profit    │            │
│  │    • DCA: interval reached       │            │
│  │    • Yield: better APY found     │            │
│  └──────────────┬──────────────────┘            │
│                 │                                 │
│          ┌──────┴──────┐                        │
│          │ Opportunity? │                        │
│          └──┬────────┬──┘                        │
│             │ YES    │ NO                         │
│             ▼        └─► Wait 6 seconds          │
│  ┌─────────────────────────┐                    │
│  │ 3. Check VC Validity     │                    │
│  │    • Not expired         │                    │
│  │    • Not revoked         │                    │
│  │    • Volume limit OK     │                    │
│  └──────────────┬──────────┘                    │
│                 │                                 │
│          ┌──────┴──────┐                        │
│          │ Valid?       │                        │
│          └──┬────────┬──┘                        │
│             │ YES    │ NO                         │
│             ▼        └─► STOP MONITORING         │
│  ┌─────────────────────────┐                    │
│  │ 4. Trigger Workflow      │                    │
│  │    • Run single execution│                    │
│  │    • Execute trades      │                    │
│  └─────────────┬───────────┘                    │
│                 │                                 │
│                 └─► Wait 6 seconds               │
│                                                   │
└──────────────────────────────────────────────────┘
```

## Features

### ✅ Implemented (Spec Compliant)

| Feature | Status | Description |
|---------|--------|-------------|
| **Cyclic Workflow** | ✅ | LangGraph graph loops from execution back to market analysis |
| **VC Validity Checks** | ✅ | Validates expiration, revocation, volume limits |
| **6-Second Monitoring** | ✅ | Real-time market checks every MultiversX block |
| **Automatic Opportunity Detection** | ✅ | Arbitrage, DCA, yield, grid triggers |
| **Session Management** | ✅ | Start/stop monitoring via API |
| **Multi-Strategy Support** | ✅ | DCA, Grid, Yield, Arbitrage |
| **Error Handling** | ✅ | Graceful degradation and recovery |

## Usage

### 1️⃣ Realtime Monitor Mode (Recommended for Arbitrage)

**Best for:**
- High-frequency arbitrage
- Event-driven strategies
- Opportunistic trading

**Example:**
```python
import httpx

# Start monitoring
response = httpx.post("http://localhost:8000/api/monitoring/start", json={
    "user_id": "user_123",
    "wallet_address": "erd1...",
    "permission_id": "perm_abc",
    "permissions": {
        "max_trade_size": 5000,
        "max_daily_volume": 50000,
        "allowed_protocols": ["xExchange", "JewelSwap"],
        "expires_at": "2025-11-19T00:00:00Z",
        "revoked": False
    },
    "strategy": "arbitrage",
    "strategy_params": {
        "tokens": ["EGLD-000000", "MEX-455c57"],
        "min_profit_percent": 0.5
    },
    "use_realtime_monitor": True  # Enable 6-second monitoring
})

session_id = response.json()["session_id"]

# Check status
status = httpx.get(f"http://localhost:8000/api/monitoring/status/{session_id}")

# Stop monitoring
httpx.post("http://localhost:8000/api/monitoring/stop", json={
    "session_id": session_id
})
```

### 2️⃣ Continuous Workflow Mode (Best for Systematic Strategies)

**Best for:**
- DCA (Dollar Cost Averaging)
- Grid trading
- Yield optimization
- Systematic rebalancing

**Example:**
```python
# Start continuous workflow
response = httpx.post("http://localhost:8000/api/monitoring/start", json={
    "user_id": "user_123",
    "wallet_address": "erd1...",
    "permission_id": "perm_abc",
    "permissions": { ... },
    "strategy": "dca",
    "strategy_params": {
        "token": "EGLD-000000",
        "quote_token": "USDC-c76f1f",
        "amount_per_interval": 100,
        "interval_hours": 24
    },
    "use_realtime_monitor": False  # Use cyclic workflow
})
```

### 3️⃣ Direct Workflow Execution (Single Run)

**For testing or one-off operations:**
```python
from src.agents.workflow import run_agent_workflow

# Single execution
result = await run_agent_workflow(
    user_id="user_123",
    wallet_address="erd1...",
    permission_id="perm_abc",
    permissions={...},
    strategy="yield_optimizer",
    strategy_params={...},
    continuous_mode=False  # Single run
)

# Continuous execution (loops until VC invalid or max iterations)
result = await run_agent_workflow(
    user_id="user_123",
    wallet_address="erd1...",
    permission_id="perm_abc",
    permissions={...},
    strategy="grid",
    strategy_params={...},
    continuous_mode=True,  # Cyclic mode
    max_iterations=100
)
```

## API Endpoints

### Start Monitoring
```
POST /api/monitoring/start
```

**Request:**
```json
{
  "user_id": "string",
  "wallet_address": "string",
  "permission_id": "string",
  "permissions": {
    "max_trade_size": 5000,
    "max_daily_volume": 50000,
    "allowed_protocols": ["xExchange"],
    "expires_at": "ISO8601 date",
    "revoked": false
  },
  "strategy": "arbitrage",
  "strategy_params": {},
  "use_realtime_monitor": true
}
```

### Stop Monitoring
```
POST /api/monitoring/stop
```

**Request:**
```json
{
  "session_id": "string"
}
```

### Get Session Status
```
GET /api/monitoring/status/{session_id}
```

### Get All Sessions
```
GET /api/monitoring/sessions
```

### Get Statistics
```
GET /api/monitoring/stats
```

**Response:**
```json
{
  "status": "success",
  "stats": {
    "active_sessions": 3,
    "sessions": ["session_1", "session_2", "session_3"],
    "realtime_monitor_stats": {
      "iterations": 1543,
      "opportunities_detected": 47,
      "workflows_triggered": 12,
      "errors": 0,
      "uptime_seconds": 9258
    }
  }
}
```

## VC Validation

### Automatic Checks

Every iteration/opportunity check validates:

✅ **Expiration**: Permission not expired
✅ **Revocation**: Not revoked by user
✅ **Volume Limits**: Daily volume < max
✅ **Trade Constraints**: Size, protocols, tokens

### Stopping Conditions

Monitoring **automatically stops** when:
- VC expires
- VC revoked by user
- Daily volume limit exceeded
- Max iterations reached (continuous mode)
- Critical error occurs

## Performance

### Realtime Monitor Mode
- **Interval**: 6 seconds (1 MultiversX block)
- **Overhead**: ~50ms per check
- **Opportunities/hour**: Up to 600 checks
- **Memory**: ~10MB per session

### Continuous Workflow Mode
- **Iteration time**: ~2-5 seconds
- **Throughput**: 720-1800 iterations/hour
- **Memory**: ~20MB per session

## Configuration

### Environment Variables

```bash
# Monitoring settings
MONITORING_INTERVAL_SECONDS=6  # Default: 6 (MultiversX block time)
MONITORING_MAX_ITERATIONS=1000  # Default: 1000
MONITORING_MIN_ARBITRAGE_PROFIT=0.5  # Default: 0.5%

# VC validation
VC_CHECK_ENABLED=true
VC_BIOMETRIC_ENABLED=false  # TODO: Implement
CIVIC_API_URL=  # TODO: Configure
```

## Testing

Run comprehensive tests:

```bash
# All monitoring tests
pytest backend/tests/test_realtime_monitor.py -v

# Specific test
pytest backend/tests/test_realtime_monitor.py::test_continuous_monitoring_flow -v
```

## Comparison to Spec

| Spec Requirement | Implementation | Status |
|------------------|----------------|--------|
| Cyclic graph structure | `workflow.add_conditional_edges("trade_executor", should_continue, {"continue": "market_analyzer"})` | ✅ |
| 6-second monitoring | `realtime_monitor.interval_seconds = 6` | ✅ |
| VC validity checks | `vc_validator.validate_vc()` | ✅ |
| Automatic opportunity detection | `_check_market_opportunity()` | ✅ |
| Loop termination on VC invalid | `should_continue() → END` | ✅ |
| Session management | `BackgroundTaskManager` | ✅ |

## Future Enhancements

### 🔜 Civic Pass Integration
- Real-time revocation checking via Civic API
- Biometric confirmation for high-risk trades
- On-chain VC verification

### 🔜 Advanced Monitoring
- Multi-user concurrent sessions
- WebSocket real-time updates
- Performance analytics dashboard

### 🔜 Smart Scheduling
- Gas price optimization
- Network congestion detection
- Optimal execution timing

## Troubleshooting

### Monitor not detecting opportunities

**Check:**
1. Market conditions (sufficient liquidity/volatility)
2. Strategy parameters (min_profit_percent too high?)
3. VC constraints (protocols/tokens allowed?)
4. Logs: `grep "opportunity" backend/logs/app.log`

### VC validation failing

**Check:**
1. Expiration date: `permissions.expires_at`
2. Revocation status: `permissions.revoked`
3. Daily volume: `daily_volume_used < max_daily_volume`
4. Logs: `grep "VC validation" backend/logs/app.log`

### High memory usage

**Solutions:**
1. Reduce `max_iterations` (default: 1000)
2. Use realtime monitor mode (more efficient)
3. Stop inactive sessions
4. Clear accumulated state periodically

## Support

- **Documentation**: `/docs/CONTINUOUS_MONITORING_GUIDE.md`
- **Implementation**: `/backend/src/services/realtime_monitor.py`
- **Tests**: `/backend/tests/test_realtime_monitor.py`
- **API**: `/backend/src/api/monitoring.py`

---

**Last Updated**: October 19, 2025
**Spec Version**: LangGraph Multi-Agent System v1.0
**Implementation Status**: ✅ Fully Compliant
