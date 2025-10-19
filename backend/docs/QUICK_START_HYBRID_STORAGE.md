# Quick Start: Enable Hybrid Price Storage

## Current Status ✅

Your system **already has**:
- ✅ In-memory price collection (running)
- ✅ Database models defined
- ✅ API endpoints working
- ✅ Collects 6 tokens every 60 seconds

**Data retention**: 7 days in memory (lost on restart)

## To Enable Full Hybrid Storage (3 Steps)

### Step 1: Initialize Database Tables (2 minutes)

Connect to your PostgreSQL database and run:

```bash
psql -U your_user -d your_database -f scripts/init_price_history.sql
```

Or if using connection string:
```bash
psql "postgresql://user:password@localhost:5432/hyperyield" -f scripts/init_price_history.sql
```

This creates:
- `token_price_history` table
- `pair_price_history` table
- Indexes for fast queries
- Helpful views and functions

### Step 2: Enable Hybrid Storage in Code (1 minute)

Update `src/main.py`:

```python
# Add import at top
from src.services.price_storage_hybrid import hybrid_storage

# Update the lifespan function
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management."""
    logger.info("Starting HyperYield API...")

    try:
        # Start price collection
        await memory_price_collector.start()

        # Start hybrid storage ← ADD THIS
        await hybrid_storage.start()

        logger.info("All services started successfully")

        yield

    finally:
        # Cleanup
        await memory_price_collector.stop()
        await hybrid_storage.stop()  # ← ADD THIS
        logger.info("All services stopped")
```

### Step 3: Restart Server (30 seconds)

```bash
# Stop current server (Ctrl+C)
# Start again
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

## Verify It's Working

### Check Collection Status
```bash
curl http://localhost:8000/api/xexchange/collector/status
```

Expected output:
```json
{
  "is_collecting": true,
  "tokens_tracked": 6,
  "total_data_points": 145,
  "collection_interval_seconds": 60
}
```

### Check Database (after 1 hour)
```sql
-- See how much data is archived
SELECT
    token_id,
    COUNT(*) as points,
    MIN(timestamp) as oldest,
    MAX(timestamp) as newest
FROM token_price_history
GROUP BY token_id;
```

### Watch Logs
```bash
# Should see archival messages every hour
grep "archival" logs/hyperyield.log
# or
tail -f logs/hyperyield.log | grep -i "archival\|hybrid"
```

## What Happens After Setup

### Immediate (0-60 minutes)
- In-memory collection continues as before
- Hybrid storage starts but has no database data yet
- Queries use memory only

### After 1 Hour
- First archival runs automatically
- Data older than 24h moved to database
- Hybrid queries start working

### After 24 Hours
- Database has 1 day of historical data
- Memory has last 24 hours
- Full hybrid mode active

### After 7 Days
- Database has 7+ days of history
- Memory still has last 24h
- Unlimited retention achieved

## Query Strategy (Automatic)

The system automatically chooses the fastest source:

| Query Time Range | Source Used | Speed |
|------------------|-------------|-------|
| Last 1 hour | Memory | Instant ⚡ |
| Last 24 hours | Memory | Instant ⚡ |
| Last 7 days | Hybrid (memory + DB) | Fast 🚀 |
| Last 30 days | Database | Fast 🚀 |
| Last 1 year | Database | Fast 🚀 |

## No Setup Required? Use Memory Only

If you don't want to set up PostgreSQL yet:

**Current mode works fine!**
- 7 days of data in memory
- Fast queries
- Automatic cleanup
- Restart loses history

To keep using memory-only mode:
- Do nothing
- System continues as-is
- No database needed

## Benefits of Hybrid Storage

### Speed 🚀
- Memory: < 1ms for recent data
- Database: < 10ms for historical data
- No performance impact

### Reliability 💾
- Survives server restarts
- No data loss
- Automatic backup

### Scalability 📈
- Unlimited history
- Efficient memory usage (24h only)
- Auto-archival

### Analytics 📊
- Backtest trading strategies
- Historical pattern analysis
- Long-term trend analysis
- AI model training

## Troubleshooting

### "Table already exists" error
This is fine! It means tables are already created. The script is idempotent (safe to run multiple times).

### Archival not running
Check logs for database connection errors:
```bash
grep "archival.*error" logs/hyperyield.log
```

Common fixes:
- Verify PostgreSQL is running
- Check database credentials in `.env`
- Ensure tables exist (run SQL script)

### High memory usage
Check retention settings in `price_storage_hybrid.py`:
```python
memory_retention_hours = 24  # Reduce if needed
```

## Advanced Configuration

### Change Archival Frequency

In `src/services/price_storage_hybrid.py`:
```python
# Archive every 30 minutes instead of 1 hour
hybrid_storage.archival_interval = 1800
```

### Change Memory Retention

```python
# Keep only 12 hours in memory
hybrid_storage.memory_retention_hours = 12
```

### Track More Tokens

In `src/services/price_collector_memory.py`:
```python
tracked_tokens = [
    "EGLD-000000",
    "MEX-455c57",
    "YOUR-TOKEN",  # Add your token
]
```

## Monitoring Queries

### Check Database Size
```sql
SELECT
    pg_size_pretty(pg_database_size('hyperyield')) as db_size;
```

### Most Active Tokens
```sql
SELECT
    token_id,
    COUNT(*) as data_points,
    pg_size_pretty(
        pg_total_relation_size('token_price_history') *
        COUNT(*) / SUM(COUNT(*)) OVER()
    ) as estimated_size
FROM token_price_history
GROUP BY token_id
ORDER BY data_points DESC
LIMIT 10;
```

### Data Collection Rate
```sql
SELECT
    DATE_TRUNC('hour', timestamp) as hour,
    COUNT(*) as points_collected
FROM token_price_history
WHERE timestamp >= NOW() - INTERVAL '24 hours'
GROUP BY hour
ORDER BY hour DESC;
```

## Summary

| Feature | Memory Only | Hybrid Storage |
|---------|-------------|----------------|
| Setup Time | 0 min ✅ | 3 min |
| Speed | Instant ⚡ | Instant ⚡ |
| Data Retention | 7 days | Unlimited ♾️ |
| Survives Restart | ❌ | ✅ |
| Disk Space | 0 MB | ~1 GB/year |
| Best For | Development | Production |

**Recommendation**: Start with memory-only, add hybrid storage when you need long-term data.
