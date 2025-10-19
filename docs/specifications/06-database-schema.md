# HyperYield - Database Schema & State Management

## Database Technology

- **Primary Database**: PostgreSQL 15+
- **Cache Layer**: Redis 7+
- **Vector Database**: Pinecone (for strategy patterns)
- **Time-Series Data**: TimescaleDB extension

## PostgreSQL Schema

### Users Table
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    wallet_address VARCHAR(62) UNIQUE NOT NULL,  -- MultiversX address
    civic_did VARCHAR(255) UNIQUE NOT NULL,
    civic_verified BOOLEAN DEFAULT FALSE,
    civic_verification_date TIMESTAMP,

    password_hash VARCHAR(255),  -- Optional, for email login
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    last_login TIMESTAMP,
    status VARCHAR(20) DEFAULT 'active',  -- active, locked, deleted

    -- Settings
    settings JSONB DEFAULT '{
        "notifications_enabled": true,
        "email_alerts": true,
        "risk_tolerance": "medium",
        "default_slippage": 0.01,
        "preferred_protocols": ["xExchange", "JewelSwap"]
    }'::jsonb,

    INDEX idx_wallet_address (wallet_address),
    INDEX idx_civic_did (civic_did),
    INDEX idx_email (email)
);
```

### Permissions Table
```sql
CREATE TABLE permissions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    agent_id UUID NOT NULL,

    -- Verifiable Credential
    credential_id VARCHAR(255) UNIQUE NOT NULL,
    credential JSONB NOT NULL,  -- Full VC JSON

    -- Permission details
    max_trade_size DECIMAL(20, 6) NOT NULL,
    max_daily_volume DECIMAL(20, 6) NOT NULL,
    allowed_protocols TEXT[] NOT NULL,
    allowed_actions TEXT[] NOT NULL,
    allowed_tokens TEXT[] NOT NULL,

    -- Risk limits
    max_slippage DECIMAL(5, 4) NOT NULL,  -- 0.02 = 2%
    stop_loss DECIMAL(5, 4) NOT NULL,     -- 0.15 = 15%
    max_leverage DECIMAL(5, 2) NOT NULL,  -- 1.0 = no leverage

    -- Lifecycle
    granted_at TIMESTAMP NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMP NOT NULL,
    revoked BOOLEAN DEFAULT FALSE,
    revoked_at TIMESTAMP,
    revoked_reason TEXT,

    -- Blockchain
    blockchain_tx VARCHAR(255),  -- MultiversX tx hash

    -- Usage tracking
    daily_volume_used DECIMAL(20, 6) DEFAULT 0,
    last_volume_reset TIMESTAMP DEFAULT NOW(),

    INDEX idx_user_id (user_id),
    INDEX idx_agent_id (agent_id),
    INDEX idx_credential_id (credential_id),
    INDEX idx_status (revoked, expires_at),
    CONSTRAINT chk_dates CHECK (expires_at > granted_at)
);
```

### Agent Sessions Table
```sql
CREATE TABLE agent_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    agent_id UUID NOT NULL,
    permission_id UUID NOT NULL REFERENCES permissions(id),

    -- Strategy
    strategy VARCHAR(50) NOT NULL,  -- dca, grid, yield_optimizer, arbitrage
    strategy_params JSONB NOT NULL,

    -- Lifecycle
    status VARCHAR(20) DEFAULT 'running',  -- running, paused, stopped, error
    started_at TIMESTAMP NOT NULL DEFAULT NOW(),
    stopped_at TIMESTAMP,
    last_activity_at TIMESTAMP DEFAULT NOW(),

    -- Performance metrics
    trades_executed INTEGER DEFAULT 0,
    trades_success INTEGER DEFAULT 0,
    trades_failed INTEGER DEFAULT 0,
    total_volume DECIMAL(20, 6) DEFAULT 0,
    total_pnl DECIMAL(20, 6) DEFAULT 0,
    avg_execution_time DECIMAL(10, 3) DEFAULT 0,  -- seconds

    -- Error tracking
    last_error TEXT,
    error_count INTEGER DEFAULT 0,

    INDEX idx_user_id (user_id),
    INDEX idx_agent_id (agent_id),
    INDEX idx_status (status),
    INDEX idx_started_at (started_at)
);
```

### Trades Table
```sql
CREATE TABLE trades (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES agent_sessions(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    -- Trade details
    type VARCHAR(50) NOT NULL,  -- swap, add_liquidity, remove_liquidity, stake, unstake, claim
    status VARCHAR(20) NOT NULL,  -- pending, executing, success, failed

    from_token VARCHAR(20) NOT NULL,
    from_amount DECIMAL(30, 18) NOT NULL,
    to_token VARCHAR(20) NOT NULL,
    to_amount DECIMAL(30, 18),
    expected_amount DECIMAL(30, 18),

    -- Execution details
    protocol VARCHAR(50) NOT NULL,
    shard INTEGER,

    -- Blockchain
    tx_hash VARCHAR(255) UNIQUE,
    block_height BIGINT,
    gas_used BIGINT,
    gas_cost_usd DECIMAL(10, 6),

    -- Timing
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    executed_at TIMESTAMP,
    confirmed_at TIMESTAMP,
    execution_time DECIMAL(10, 3),  -- seconds

    -- Performance
    slippage DECIMAL(10, 6),
    pnl DECIMAL(20, 6),
    pnl_pct DECIMAL(10, 6),

    -- Agent decision context
    agent_reasoning JSONB,  -- Store agent's decision rationale

    INDEX idx_session_id (session_id),
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at),
    INDEX idx_tx_hash (tx_hash),
    INDEX idx_type (type)
);

-- Convert to TimescaleDB hypertable for efficient time-series queries
SELECT create_hypertable('trades', 'created_at');
```

### Market Data Table
```sql
CREATE TABLE market_data (
    id BIGSERIAL PRIMARY KEY,
    pair VARCHAR(50) NOT NULL,
    protocol VARCHAR(50) NOT NULL,
    shard INTEGER,

    price DECIMAL(30, 18) NOT NULL,
    volume_24h DECIMAL(20, 6),
    liquidity DECIMAL(20, 6),
    apy DECIMAL(10, 4),

    change_1h DECIMAL(10, 6),
    change_24h DECIMAL(10, 6),
    change_pct_1h DECIMAL(10, 6),
    change_pct_24h DECIMAL(10, 6),

    timestamp TIMESTAMP NOT NULL DEFAULT NOW(),

    INDEX idx_pair_timestamp (pair, timestamp DESC),
    INDEX idx_protocol (protocol),
    INDEX idx_timestamp (timestamp DESC)
);

-- Convert to TimescaleDB hypertable
SELECT create_hypertable('market_data', 'timestamp');

-- Compression policy (compress data older than 7 days)
SELECT add_compression_policy('market_data', INTERVAL '7 days');
```

### Opportunities Table
```sql
CREATE TABLE opportunities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    type VARCHAR(50) NOT NULL,  -- arbitrage, yield_farming, rebalance
    pair VARCHAR(50),
    pool VARCHAR(100),
    protocol VARCHAR(50) NOT NULL,

    profit_potential DECIMAL(10, 6) NOT NULL,  -- percentage
    confidence DECIMAL(5, 4) NOT NULL,  -- 0-1
    risk_level VARCHAR(20) NOT NULL,  -- low, medium, high

    details JSONB NOT NULL,
    estimated_execution_time INTEGER,  -- seconds

    detected_at TIMESTAMP NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMP,
    executed BOOLEAN DEFAULT FALSE,
    executed_by UUID REFERENCES agent_sessions(id),

    INDEX idx_type (type),
    INDEX idx_detected_at (detected_at DESC),
    INDEX idx_executed (executed)
);
```

### Audit Log Table
```sql
CREATE TABLE audit_log (
    id BIGSERIAL PRIMARY KEY,
    timestamp TIMESTAMP NOT NULL DEFAULT NOW(),

    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    agent_id UUID,

    action_type VARCHAR(50) NOT NULL,
    action_details JSONB NOT NULL,

    blockchain_tx VARCHAR(255),
    ip_address INET,
    user_agent TEXT,

    severity VARCHAR(20) DEFAULT 'info',  -- info, warning, error, critical

    INDEX idx_user_timestamp (user_id, timestamp DESC),
    INDEX idx_action_type (action_type),
    INDEX idx_timestamp (timestamp DESC),
    INDEX idx_severity (severity)
);

-- Convert to TimescaleDB hypertable
SELECT create_hypertable('audit_log', 'timestamp');

-- Retention policy (keep 90 days)
SELECT add_retention_policy('audit_log', INTERVAL '90 days');
```

### Portfolio Snapshots Table
```sql
CREATE TABLE portfolio_snapshots (
    id BIGSERIAL PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    timestamp TIMESTAMP NOT NULL DEFAULT NOW(),

    total_value_usd DECIMAL(20, 6) NOT NULL,

    -- Balances
    balances JSONB NOT NULL,  -- {"EGLD": 100, "USDC": 5000}

    -- Positions
    liquidity_positions JSONB,  -- [{pool: "EGLD-USDC", value: 3000, apy: 32.5}]
    farming_positions JSONB,    -- [{farm: "EGLD-MEX", value: 2000, apy: 45.8}]

    -- Performance
    pnl_24h DECIMAL(20, 6),
    pnl_7d DECIMAL(20, 6),
    pnl_30d DECIMAL(20, 6),
    pnl_all_time DECIMAL(20, 6),

    INDEX idx_user_timestamp (user_id, timestamp DESC)
);

-- Convert to TimescaleDB hypertable
SELECT create_hypertable('portfolio_snapshots', 'timestamp');

-- Continuous aggregate for daily stats
CREATE MATERIALIZED VIEW portfolio_daily
WITH (timescaledb.continuous) AS
SELECT
    user_id,
    time_bucket('1 day', timestamp) AS day,
    first(total_value_usd, timestamp) AS opening_value,
    last(total_value_usd, timestamp) AS closing_value,
    max(total_value_usd) AS high_value,
    min(total_value_usd) AS low_value,
    avg(total_value_usd) AS avg_value
FROM portfolio_snapshots
GROUP BY user_id, day;

-- Refresh policy
SELECT add_continuous_aggregate_policy('portfolio_daily',
    start_offset => INTERVAL '3 days',
    end_offset => INTERVAL '1 hour',
    schedule_interval => INTERVAL '1 hour');
```

## Redis Caching Strategy

### Cache Keys
```python
# Price feeds (TTL: 30 seconds)
CACHE_KEY_PRICE = "price:{pair}:{protocol}"
# Example: "price:EGLD/USDC:xExchange"

# Market data (TTL: 60 seconds)
CACHE_KEY_MARKET = "market:{pair}"
# Example: "market:EGLD/USDC"

# User portfolio (TTL: 5 minutes)
CACHE_KEY_PORTFOLIO = "portfolio:{user_id}"
# Example: "portfolio:usr_abc123"

# Agent session state (TTL: until stopped)
CACHE_KEY_SESSION = "session:{session_id}"
# Example: "session:sess_xyz789"

# Permission validation (TTL: 1 minute)
CACHE_KEY_PERMISSION = "permission:{user_id}:{agent_id}"
# Example: "permission:usr_abc123:agent_xyz789"
```

### Cache Implementation
```python
import redis.asyncio as redis
import json
from typing import Optional, Any
from datetime import timedelta

class CacheManager:
    def __init__(self, redis_url: str):
        self.redis = redis.from_url(redis_url)

    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        value = await self.redis.get(key)
        if value:
            return json.loads(value)
        return None

    async def set(self, key: str, value: Any, ttl: int = None):
        """Set value in cache with optional TTL"""
        serialized = json.dumps(value)
        if ttl:
            await self.redis.setex(key, ttl, serialized)
        else:
            await self.redis.set(key, serialized)

    async def delete(self, key: str):
        """Delete key from cache"""
        await self.redis.delete(key)

    async def get_price(self, pair: str, protocol: str) -> Optional[dict]:
        """Get cached price"""
        key = f"price:{pair}:{protocol}"
        return await self.get(key)

    async def set_price(self, pair: str, protocol: str, price_data: dict):
        """Cache price with 30 second TTL"""
        key = f"price:{pair}:{protocol}"
        await self.set(key, price_data, ttl=30)

    async def get_portfolio(self, user_id: str) -> Optional[dict]:
        """Get cached portfolio"""
        key = f"portfolio:{user_id}"
        return await self.get(key)

    async def set_portfolio(self, user_id: str, portfolio: dict):
        """Cache portfolio with 5 minute TTL"""
        key = f"portfolio:{user_id}"
        await self.set(key, portfolio, ttl=300)

    async def invalidate_portfolio(self, user_id: str):
        """Invalidate portfolio cache after trade"""
        key = f"portfolio:{user_id}"
        await self.delete(key)
```

## LangGraph State Management

### Agent State Schema
```python
from typing import TypedDict, List, Optional, Annotated
from datetime import datetime
from langgraph.graph import add_messages

class AgentState(TypedDict):
    """
    State shared across all agents in LangGraph workflow
    """

    # User context
    user_id: str
    wallet_address: str
    permission_id: str
    permissions: dict

    # Market data
    market_analysis: Optional[dict]
    price_feeds: dict
    opportunities: List[dict]

    # Strategy
    strategy: str  # dca, grid, yield_optimizer, arbitrage
    strategy_params: dict
    proposed_trades: List[dict]

    # Risk management
    approved_trades: List[dict]
    rejected_trades: List[dict]
    risk_assessment: dict

    # Execution
    executing_trades: List[dict]
    executed_trades: List[dict]
    failed_trades: List[dict]

    # Coordination
    current_agent: str
    workflow_status: str  # running, waiting, completed, error
    iteration_count: int

    # Messages (for agent communication)
    messages: Annotated[List[dict], add_messages]

    # Errors
    errors: List[dict]

    # Timestamp
    timestamp: datetime
```

### State Persistence
```python
from langgraph.checkpoint.postgres import PostgresSaver
import asyncpg

# PostgreSQL-backed state persistence
async def create_checkpointer():
    """
    Create PostgreSQL checkpointer for LangGraph state
    """
    pool = await asyncpg.create_pool(
        host="localhost",
        port=5432,
        database="hyperyield",
        user="postgres",
        password="password"
    )

    checkpointer = PostgresSaver(pool)
    await checkpointer.setup()

    return checkpointer

# Use in LangGraph workflow
from langgraph.graph import StateGraph

workflow = StateGraph(AgentState)
# ... add nodes and edges ...

checkpointer = await create_checkpointer()
app = workflow.compile(checkpointer=checkpointer)

# Execute with state persistence
config = {"configurable": {"thread_id": f"session_{session_id}"}}
result = await app.ainvoke(initial_state, config=config)

# Resume from checkpoint
resumed_state = await app.aget_state(config)
```

## Vector Database (Pinecone)

### Strategy Pattern Storage
```python
from pinecone import Pinecone, ServerlessSpec

# Initialize Pinecone
pc = Pinecone(api_key="your-api-key")

# Create index for strategy patterns
index_name = "hyperyield-strategies"
pc.create_index(
    name=index_name,
    dimension=1536,  # OpenAI embedding dimension
    metric="cosine",
    spec=ServerlessSpec(
        cloud="aws",
        region="us-east-1"
    )
)

index = pc.Index(index_name)

# Store strategy pattern
from openai import OpenAI

openai_client = OpenAI()

async def store_strategy_pattern(
    strategy_id: str,
    strategy_data: dict,
    performance: float
):
    """
    Store successful strategy pattern for future reference
    """
    # Create text representation
    strategy_text = f"""
    Strategy: {strategy_data['strategy']}
    Parameters: {json.dumps(strategy_data['params'])}
    Market conditions: {json.dumps(strategy_data['market_conditions'])}
    Performance: {performance}% PnL
    """

    # Generate embedding
    response = openai_client.embeddings.create(
        model="text-embedding-ada-002",
        input=strategy_text
    )
    embedding = response.data[0].embedding

    # Store in Pinecone
    index.upsert(vectors=[{
        "id": strategy_id,
        "values": embedding,
        "metadata": {
            "strategy": strategy_data['strategy'],
            "params": strategy_data['params'],
            "performance": performance,
            "timestamp": datetime.now().isoformat()
        }
    }])

# Query similar strategies
async def find_similar_strategies(
    current_market_conditions: dict,
    top_k: int = 5
):
    """
    Find similar successful strategies for current market
    """
    query_text = f"Market conditions: {json.dumps(current_market_conditions)}"

    response = openai_client.embeddings.create(
        model="text-embedding-ada-002",
        input=query_text
    )
    query_embedding = response.data[0].embedding

    # Search Pinecone
    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True
    )

    return [
        {
            "strategy": match.metadata['strategy'],
            "params": match.metadata['params'],
            "performance": match.metadata['performance'],
            "similarity": match.score
        }
        for match in results.matches
    ]
```

## Database Queries

### Performance-Critical Queries

#### Get Active Permissions
```sql
-- Optimized with index on (user_id, revoked, expires_at)
SELECT *
FROM permissions
WHERE user_id = $1
  AND revoked = FALSE
  AND expires_at > NOW()
ORDER BY granted_at DESC;
```

#### Get Recent Trades with Performance
```sql
-- Uses TimescaleDB hypertable optimization
SELECT
    DATE_TRUNC('hour', created_at) AS hour,
    COUNT(*) AS trade_count,
    SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) AS success_count,
    AVG(execution_time) AS avg_execution_time,
    SUM(pnl) AS total_pnl
FROM trades
WHERE user_id = $1
  AND created_at > NOW() - INTERVAL '24 hours'
GROUP BY hour
ORDER BY hour DESC;
```

#### Get Portfolio Performance
```sql
-- Uses continuous aggregate
SELECT
    day,
    closing_value - opening_value AS daily_pnl,
    (closing_value - opening_value) / opening_value * 100 AS daily_pnl_pct
FROM portfolio_daily
WHERE user_id = $1
  AND day > NOW() - INTERVAL '30 days'
ORDER BY day DESC;
```

## Backup & Recovery

### Automated Backups
```bash
# Daily PostgreSQL backup
pg_dump -h localhost -U postgres hyperyield | gzip > /backups/hyperyield_$(date +%Y%m%d).sql.gz

# Retention: 7 daily, 4 weekly, 12 monthly
```

### Disaster Recovery
```sql
-- Point-in-time recovery with WAL archiving
archive_mode = on
archive_command = 'cp %p /archive/%f'
wal_level = replica
```
