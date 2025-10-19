# HyperYield - Multi-Agent Architecture

## Agent System Overview

HyperYield uses a LangGraph-based multi-agent system with four specialized agents working in coordination to execute autonomous DeFi trading strategies.

## Agent Topology

```
           ┌─────────────────────────┐
           │   User Permission      │
           │   (Verifiable Credential)│
           └───────────┬─────────────┘
                       │
           ┌───────────▼─────────────┐
           │   Agent Coordinator     │
           │   (LangGraph State)     │
           └───────────┬─────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
┌───────▼──────┐ ┌────▼────┐ ┌───────▼──────┐
│Market Analysis│ │Strategy │ │Risk Management│
│    Agent      │ │ Agent   │ │    Agent      │
└───────┬───────┘ └────┬────┘ └───────┬──────┘
        │              │              │
        └──────────────┼──────────────┘
                       │
           ┌───────────▼─────────────┐
           │   Execution Agent       │
           │   (MultiversX TX)       │
           └─────────────────────────┘
```

## Agent Descriptions

### 1. Market Analysis Agent

**Responsibility**: Monitor and analyze market conditions across MultiversX DeFi protocols.

**Capabilities**:
- Real-time price monitoring (xExchange, JewelSwap)
- APY tracking across yield farming pools
- Liquidity depth analysis
- Cross-shard price discovery
- Market trend detection (bull/bear/sideways)
- Volume analysis
- Volatility calculation

**Input Data**:
```python
{
    "price_feeds": ["EGLD/USDC", "MEX/EGLD", "JEW/EGLD"],
    "pools": ["xExchange LP pools", "JewelSwap farms"],
    "timeframe": "1m, 5m, 15m, 1h",
    "shards": [0, 1, 2]  # Monitor multiple shards
}
```

**Output**:
```python
{
    "market_state": "bullish | bearish | sideways",
    "opportunities": [
        {
            "type": "arbitrage",
            "pair": "EGLD/USDC",
            "buy_shard": 0,
            "sell_shard": 1,
            "profit_potential": 0.0125,  # 1.25%
            "confidence": 0.87
        }
    ],
    "apy_rankings": [
        {"protocol": "JewelSwap", "pool": "EGLD-MEX", "apy": 45.2},
        {"protocol": "xExchange", "pool": "EGLD-USDC", "apy": 32.1}
    ],
    "volatility_index": 0.34,
    "recommended_action": "enter_position | exit_position | hold | rebalance"
}
```

**LLM Prompt Template**:
```
You are a Market Analysis Agent for HyperYield DeFi trading system.

Current Market Data:
{market_data}

Your tasks:
1. Analyze current market conditions
2. Identify trading opportunities (arbitrage, yield farming, rebalancing)
3. Calculate profit potential and risk levels
4. Provide actionable recommendations

Output format: JSON with market_state, opportunities, apy_rankings, volatility_index
```

### 2. Strategy Agent

**Responsibility**: Execute trading strategies based on market analysis.

**Supported Strategies**:
1. **Dollar Cost Averaging (DCA)**
   - Buy fixed amount at regular intervals
   - Reduce timing risk

2. **Grid Trading**
   - Place buy/sell orders at price intervals
   - Profit from volatility

3. **Yield Optimization**
   - Automatically move funds to highest APY pools
   - Compound rewards

4. **Cross-Shard Arbitrage**
   - Exploit price differences across shards
   - Sub-second execution required

5. **Rebalancing**
   - Maintain target portfolio allocation
   - Minimize drift

**Input Data**:
```python
{
    "market_analysis": {/* from Market Analysis Agent */},
    "user_strategy": "dca | grid | yield_optimizer | arbitrage",
    "portfolio_state": {
        "holdings": {"EGLD": 100, "USDC": 5000},
        "positions": [
            {"pool": "EGLD-USDC", "liquidity": 2500, "apy": 32.1}
        ]
    },
    "strategy_params": {
        "dca_amount": 100,
        "dca_interval": "1h",
        "grid_levels": 10,
        "grid_range": [50, 100],
        "rebalance_threshold": 0.05
    }
}
```

**Output**:
```python
{
    "proposed_trades": [
        {
            "action": "swap",
            "from_token": "USDC",
            "to_token": "EGLD",
            "amount": 100,
            "expected_output": 1.25,
            "dex": "xExchange",
            "shard": 0,
            "rationale": "DCA buy signal at target interval"
        },
        {
            "action": "provide_liquidity",
            "pool": "EGLD-USDC",
            "amounts": {"EGLD": 10, "USDC": 800},
            "expected_apy": 35.2,
            "rationale": "Higher APY than current position"
        }
    ],
    "strategy_state": "active",
    "next_action_time": "2025-10-09T14:00:00Z"
}
```

**LLM Prompt Template**:
```
You are a Strategy Agent for HyperYield DeFi trading system.

Market Analysis:
{market_analysis}

User Strategy: {strategy_type}
Portfolio State: {portfolio}
Strategy Parameters: {params}

Your tasks:
1. Based on market analysis, determine if strategy conditions are met
2. Calculate optimal trade sizes
3. Select best DEX/pool for execution
4. Provide rationale for each proposed trade

Constraints:
- Max trade size: {max_trade_size}
- Max slippage: {max_slippage}
- Allowed protocols: {allowed_protocols}

Output format: JSON with proposed_trades array
```

### 3. Risk Management Agent

**Responsibility**: Validate trades against risk parameters and prevent dangerous operations.

**Risk Checks**:
1. **Position Sizing**
   - Validate trade size within limits
   - Check portfolio concentration

2. **Slippage Protection**
   - Estimate price impact
   - Reject if exceeds max slippage

3. **Liquidity Validation**
   - Ensure sufficient liquidity
   - Avoid price manipulation

4. **Stop Loss Monitoring**
   - Track position P&L
   - Auto-exit on stop loss breach

5. **Correlation Risk**
   - Prevent over-exposure to correlated assets

6. **Smart Contract Risk**
   - Check contract audit status
   - Validate protocol security score

**Input Data**:
```python
{
    "proposed_trades": [/* from Strategy Agent */],
    "user_permissions": {
        "max_trade_size": 5000,
        "max_daily_volume": 20000,
        "risk_limits": {
            "max_slippage": 0.02,
            "stop_loss": 0.15,
            "max_leverage": 1.0
        }
    },
    "portfolio_state": {/* current holdings */},
    "market_conditions": {/* from Market Analysis */}
}
```

**Output**:
```python
{
    "approved_trades": [
        {
            "trade_id": "trade_001",
            "approved": true,
            "risk_score": 0.34,  # 0-1 scale
            "warnings": []
        }
    ],
    "rejected_trades": [
        {
            "trade_id": "trade_002",
            "approved": false,
            "risk_score": 0.78,
            "rejection_reason": "Exceeds max slippage threshold",
            "recommendations": "Reduce trade size by 50% or wait for better liquidity"
        }
    ],
    "portfolio_risk": {
        "total_exposure": 8500,
        "concentration_risk": 0.42,
        "liquidation_risk": 0.05,
        "overall_risk_score": 0.38
    }
}
```

**LLM Prompt Template**:
```
You are a Risk Management Agent for HyperYield DeFi trading system.

Proposed Trades:
{proposed_trades}

User Permissions:
{permissions}

Current Portfolio:
{portfolio}

Your tasks:
1. Validate each trade against user permissions
2. Calculate risk scores (position size, slippage, liquidity)
3. Check stop loss conditions
4. Assess portfolio-level risk
5. Approve/reject trades with detailed reasoning

Output format: JSON with approved_trades, rejected_trades, portfolio_risk
```

### 4. Execution Agent

**Responsibility**: Submit approved trades to MultiversX blockchain.

**Capabilities**:
- Transaction construction and signing
- Gas estimation and optimization
- Nonce management
- Transaction monitoring
- Error handling and retries
- Cross-shard transaction coordination

**Input Data**:
```python
{
    "approved_trades": [/* from Risk Management Agent */],
    "user_wallet": {
        "address": "erd1...",
        "signer": "delegated_signer"  # Agent has limited signing authority
    },
    "execution_params": {
        "gas_price": "auto",
        "priority": "normal",
        "timeout": 30
    }
}
```

**Output**:
```python
{
    "executed_trades": [
        {
            "trade_id": "trade_001",
            "status": "success",
            "tx_hash": "0xabc123...",
            "block_height": 12345678,
            "gas_used": 15000000,
            "execution_time": 6.2,  # seconds
            "actual_output": 1.24,  # vs expected 1.25
            "slippage": 0.008  # 0.8%
        }
    ],
    "failed_trades": [
        {
            "trade_id": "trade_003",
            "status": "failed",
            "error": "Insufficient liquidity",
            "retry_possible": true,
            "retry_after": "60s"
        }
    ]
}
```

**LLM Prompt Template**:
```
You are an Execution Agent for HyperYield DeFi trading system.

Approved Trades:
{approved_trades}

Your tasks:
1. Construct MultiversX transactions for each trade
2. Estimate gas and optimize for cost
3. Submit transactions to appropriate shard
4. Monitor transaction status
5. Handle errors and determine if retry is appropriate

Output format: JSON with executed_trades, failed_trades
```

## Agent Coordination (LangGraph State)

### State Schema

```python
from typing import TypedDict, List, Optional
from datetime import datetime

class AgentState(TypedDict):
    # User context
    user_id: str
    permissions: dict

    # Market data
    market_analysis: Optional[dict]
    price_feeds: dict

    # Strategy
    proposed_trades: List[dict]
    strategy_state: str

    # Risk management
    approved_trades: List[dict]
    rejected_trades: List[dict]
    risk_assessment: dict

    # Execution
    executed_trades: List[dict]
    failed_trades: List[dict]

    # Coordination
    current_agent: str
    workflow_status: str
    errors: List[str]
    timestamp: datetime
```

### Workflow Graph

```python
from langgraph.graph import StateGraph, END

workflow = StateGraph(AgentState)

# Add agent nodes
workflow.add_node("market_analysis", market_analysis_agent)
workflow.add_node("strategy", strategy_agent)
workflow.add_node("risk_management", risk_management_agent)
workflow.add_node("execution", execution_agent)

# Define edges (flow)
workflow.set_entry_point("market_analysis")
workflow.add_edge("market_analysis", "strategy")
workflow.add_edge("strategy", "risk_management")

# Conditional edge: only execute if trades approved
def should_execute(state: AgentState) -> str:
    if len(state["approved_trades"]) > 0:
        return "execution"
    return END

workflow.add_conditional_edges(
    "risk_management",
    should_execute,
    {
        "execution": "execution",
        END: END
    }
)

workflow.add_edge("execution", END)

app = workflow.compile()
```

### Execution Cycle

1. **Market Analysis** (every 30 seconds)
   - Fetch price feeds
   - Analyze market conditions
   - Identify opportunities

2. **Strategy Evaluation** (when opportunity detected)
   - Check strategy conditions
   - Calculate trade parameters
   - Propose trades

3. **Risk Validation** (for each proposed trade)
   - Validate permissions
   - Calculate risk scores
   - Approve/reject

4. **Execution** (for approved trades)
   - Submit to blockchain
   - Monitor confirmation
   - Update portfolio state

5. **Loop** (return to Market Analysis)

## Agent Communication Protocol

### Message Format

```python
{
    "from_agent": "market_analysis",
    "to_agent": "strategy",
    "message_type": "analysis_complete",
    "timestamp": "2025-10-09T12:34:56Z",
    "data": {/* agent-specific output */},
    "priority": "high | normal | low"
}
```

### Error Handling

Each agent implements error recovery:

```python
try:
    result = agent.execute(state)
except AgentError as e:
    state["errors"].append({
        "agent": agent.name,
        "error": str(e),
        "timestamp": datetime.now(),
        "recoverable": e.recoverable
    })

    if e.recoverable:
        # Retry with exponential backoff
        time.sleep(2 ** retry_count)
        result = agent.execute(state)
    else:
        # Escalate to user notification
        notify_user(state["user_id"], f"Agent {agent.name} failed: {e}")
        return END
```

## Performance Optimization

### Parallel Execution

For independent operations, agents run in parallel:

```python
# Market analysis can monitor multiple shards concurrently
async def market_analysis_agent(state: AgentState):
    tasks = [
        analyze_shard(0),
        analyze_shard(1),
        analyze_shard(2)
    ]
    results = await asyncio.gather(*tasks)
    return merge_results(results)
```

### Caching

Frequently accessed data is cached:

```python
@cached(ttl=30)  # 30 second cache
def get_price_feed(token_pair: str):
    return fetch_from_dex(token_pair)
```

### Agent Pooling

Multiple agent instances for high-throughput:

```python
agent_pool = {
    "market_analysis": [Agent() for _ in range(5)],
    "strategy": [Agent() for _ in range(3)],
    "risk_management": [Agent() for _ in range(3)],
    "execution": [Agent() for _ in range(2)]
}
```

## Monitoring & Observability

### Agent Metrics

```python
{
    "agent_name": "market_analysis",
    "metrics": {
        "executions_total": 1250,
        "executions_success": 1245,
        "executions_failed": 5,
        "avg_execution_time": 0.087,  # seconds
        "p95_execution_time": 0.124,
        "llm_tokens_used": 45000,
        "llm_cost": 0.23  # USD
    }
}
```

### Distributed Tracing

Each workflow execution has a trace ID:

```python
trace_id = f"workflow_{user_id}_{timestamp}"

with tracer.span("market_analysis", trace_id=trace_id):
    result = market_analysis_agent(state)

with tracer.span("strategy", trace_id=trace_id):
    result = strategy_agent(state)
```

## Testing Strategy

### Unit Tests

Each agent tested in isolation:

```python
def test_market_analysis_agent():
    state = create_mock_state()
    result = market_analysis_agent(state)

    assert "market_state" in result
    assert result["market_state"] in ["bullish", "bearish", "sideways"]
    assert len(result["opportunities"]) >= 0
```

### Integration Tests

Full workflow testing:

```python
def test_full_workflow():
    state = create_test_state()
    result = app.invoke(state)

    assert "executed_trades" in result
    assert all(t["status"] == "success" for t in result["executed_trades"])
```

### Simulation Tests

Backtest strategies on historical data:

```python
def test_dca_strategy_backtest():
    historical_data = load_price_history("EGLD/USDC", "2024-01-01", "2024-12-31")
    result = simulate_strategy("dca", historical_data)

    assert result["total_return"] > 0
    assert result["sharpe_ratio"] > 1.5
```
