# Hybrid Price Storage System

## Overview

The hybrid price storage system combines **in-memory storage** (fast) with **database persistence** (permanent) to provide the best of both worlds for historical price data.

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   Price Collection                   │
│         (Every 60s from xExchange GraphQL)          │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
         ┌─────────────────────────────┐
         │   In-Memory Storage (Fast)   │
         │   • Last 24 hours            │
         │   • 10,000 points/token     │
         │   • OHLC candles            │
         │   • Instant queries         │
         └─────────────┬───────────────┘
                       │
            Every Hour │ Archive
                       │
                       ▼
         ┌─────────────────────────────┐
         │   PostgreSQL (Persistent)    │
         │   • Unlimited history        │
         │   • Survives restarts       │
         │   • Indexed queries         │
         │   • Long-term analytics     │
         └─────────────────────────────┘
```

## Components

### 1. In-Memory Collector (`price_collector_memory.py`)
- Collects prices every 60 seconds
- Stores in Python dictionary
- Keeps 10,000 points per token (~7 days @ 1min intervals)
- Provides OHLC resampling
- **Status**: ✅ Already implemented and running

### 2. Database Models (`models/price_history.py`)
```python
TokenPriceHistory:
  - token_id (indexed)
  - price_usd
  - volume_24h
  - timestamp (indexed)
  - source
  - Composite indexes for time-range queries

PairPriceHistory:
  - pair_address (indexed)
  - token0_id, token1_id
  - token0_price_usd, token1_price_usd
  - tvl_usd, volume_24h_usd
  - timestamp (indexed)
```

### 3. Hybrid Storage Service (`services/price_storage_hybrid.py`)
Intelligently routes queries:
- **Recent data (< 24h)**: Query memory → Ultra-fast
- **Historical data (> 24h)**: Query database → Persistent
- **Spanning both**: Combine both sources seamlessly

Automatic archival:
- Runs every hour
- Moves data older than 24h from memory → database
- Removes archived data from memory
- Prevents duplicate entries

## Setup Instructions

### Step 1: Initialize Database Tables

Run this SQL to create the price history tables:

```sql
-- Create token price history table
CREATE TABLE IF NOT EXISTS token_price_history (
    id BIGSERIAL PRIMARY KEY,
    token_id VARCHAR(50) NOT NULL,
    price_usd NUMERIC(24, 8) NOT NULL,
    volume_24h NUMERIC(24, 2),
    timestamp TIMESTAMP NOT NULL,
    source VARCHAR(50) NOT NULL DEFAULT 'xExchange'
);

-- Create indexes for efficient queries
CREATE INDEX IF NOT EXISTS idx_token_timestamp ON token_price_history (token_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_timestamp_token ON token_price_history (timestamp, token_id);

-- Create pair price history table
CREATE TABLE IF NOT EXISTS pair_price_history (
    id BIGSERIAL PRIMARY KEY,
    pair_address VARCHAR(100) NOT NULL,
    token0_id VARCHAR(50) NOT NULL,
    token1_id VARCHAR(50) NOT NULL,
    token0_price_usd NUMERIC(24, 8) NOT NULL,
    token1_price_usd NUMERIC(24, 8) NOT NULL,
    tvl_usd NUMERIC(24, 2),
    volume_24h_usd NUMERIC(24, 2),
    timestamp TIMESTAMP NOT NULL,
    source VARCHAR(50) NOT NULL DEFAULT 'xExchange'
);

-- Create index for pair queries
CREATE INDEX IF NOT EXISTS idx_pair_timestamp ON pair_price_history (pair_address, timestamp);
```

### Step 2: Enable Hybrid Storage

Update `src/main.py` to start hybrid storage:

```python
from src.services.price_storage_hybrid import hybrid_storage

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management."""
    logger.info("Starting HyperYield API...")

    # Start price collection (already running)
    await memory_price_collector.start()

    # Start hybrid storage archival
    await hybrid_storage.start()  # ← Add this line

    yield

    # Cleanup
    await memory_price_collector.stop()
    await hybrid_storage.stop()  # ← Add this line
```

### Step 3: Update API Endpoints (Optional)

For better performance, update `/xexchange/history/{token_id}` to use hybrid storage:

```python
from src.services.price_storage_hybrid import hybrid_storage

@router.get("/history/{token_id}")
async def get_price_history(
    token_id: str,
    interval: str = Query("1h", regex="^(1m|5m|15m|1h|4h|1d)$"),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db)  # Add database dependency
):
    """Get price history using hybrid storage."""
    # ... calculate times ...

    # Use hybrid storage for seamless memory + database queries
    history = await hybrid_storage.get_price_history(
        token_id=token_id,
        start_time=start_time,
        end_time=end_time,
        interval_minutes=minutes,
        db=db
    )

    return history
```

## Benefits

### Performance
- **Instant queries** for recent data (< 24h) from memory
- **Fast indexed queries** for historical data from PostgreSQL
- **Automatic optimization**: System chooses fastest source

### Reliability
- **Data survives restarts**: Historical data in PostgreSQL
- **Graceful degradation**: Falls back to memory if DB fails
- **No data loss**: Hourly archival ensures persistence

### Scalability
- **Memory efficient**: Only 24h in RAM
- **Unlimited history**: PostgreSQL can store years
- **Auto-cleanup**: Old data automatically archived

## Monitoring

### Check Collection Status
```bash
curl http://localhost:8000/api/xexchange/collector/status
```

### Check Hybrid Storage Stats
```python
from src.services.price_storage_hybrid import hybrid_storage

stats = hybrid_storage.get_stats()
print(stats)
# Output:
# {
#   "memory": {
#     "tokens_tracked": 6,
#     "total_points": 1440,  # 24h @ 1min = 1440 points
#     "is_running": True
#   },
#   "archival": {
#     "is_running": True,
#     "interval_seconds": 3600,
#     "retention_hours": 24
#   },
#   "strategy": "hybrid (memory + database)"
# }
```

### Query Database Directly
```sql
-- Check how much historical data is stored
SELECT
    token_id,
    COUNT(*) as data_points,
    MIN(timestamp) as oldest,
    MAX(timestamp) as newest
FROM token_price_history
GROUP BY token_id;

-- Check data for specific token
SELECT
    timestamp,
    price_usd,
    source
FROM token_price_history
WHERE token_id = 'EGLD-000000'
ORDER BY timestamp DESC
LIMIT 100;
```

## Troubleshooting

### Data Not Archiving?
Check logs for archival errors:
```bash
grep "archival" logs/hyperyield.log
```

Common issues:
- Database connection failed
- Insufficient permissions
- Disk space full

### Queries Slow?
1. Check if indexes exist:
```sql
SELECT * FROM pg_indexes WHERE tablename = 'token_price_history';
```

2. Analyze query performance:
```sql
EXPLAIN ANALYZE
SELECT * FROM token_price_history
WHERE token_id = 'EGLD-000000'
AND timestamp >= NOW() - INTERVAL '7 days';
```

### Memory Usage Growing?
The in-memory collector limits itself to 10,000 points per token.
If memory grows beyond expected:
1. Check `memory_price_collector.max_history_points`
2. Reduce `memory_retention_hours` in hybrid storage
3. Increase archival frequency

## Configuration

### Adjust Retention Period
```python
# In price_storage_hybrid.py
hybrid_storage.memory_retention_hours = 12  # Keep only 12h in memory
```

### Adjust Archival Frequency
```python
# In price_storage_hybrid.py
hybrid_storage.archival_interval = 1800  # Archive every 30 minutes
```

### Track Additional Tokens
```python
# In price_collector_memory.py
memory_price_collector.tracked_tokens.append("NEW-TOKEN")
```

## Future Enhancements

1. **Pair Data Collection**: Collect full pair data (liquidity, volume) not just prices
2. **Multiple DEX Support**: Collect from JewelSwap, OneDex, etc.
3. **Real-time WebSocket**: Push live price updates to frontend
4. **Data Aggregation**: Pre-compute popular timeframes (1d, 1w, 1m candles)
5. **Backup & Export**: S3 backup for disaster recovery
6. **Analytics**: Volume analysis, volatility metrics, correlation studies

## Current Status

✅ **Working Now**:
- In-memory price collection (60s intervals)
- API endpoints for real-time data
- Database models defined

🚧 **To Enable**:
1. Run SQL script to create tables
2. Update main.py to start hybrid storage
3. Optionally update API endpoints

📊 **Data Available**:
- Last 7 days: In memory (fast queries)
- Beyond 7 days: Will be in database after archival runs
- Retention: Unlimited (PostgreSQL)

## Summary

The hybrid approach gives you:
- 🚀 **Speed**: Memory for recent data
- 💾 **Persistence**: Database for history
- 🔄 **Automatic**: Archival every hour
- 📈 **Scalable**: Unlimited history
- 🛡️ **Reliable**: Survives restarts

**Current**: In-memory only (7 days)
**After Setup**: Hybrid (unlimited history with fast queries)
