# 📊 How to View Your Database Data

## 🎯 Current Progress (Updated Every Minute)

**Status:** ✅ Collecting data successfully!

```
Total Data Points: 54
Tokens Tracked: 6
Collection Started: Oct 17, 2025 at 23:26
Latest Collection: Oct 17, 2025 at 23:36
Success Rate: 100.0%
Data Loss: 0%
```

**Collection Rate:**
- Every 60 seconds
- 6 tokens per collection
- 360 data points per hour
- 8,640 data points per day

---

## 🔍 Method 1: Quick Status Check (Fastest)

### Check Collection Progress
```bash
curl http://localhost:8000/api/xexchange/collector/status
```

**What you see:**
- Total data points collected
- Database write success rate
- Number of tokens tracked
- Collection interval
- Data safety status

**Example output:**
```json
{
  "mode": "dual-write (memory + database)",
  "is_collecting": true,
  "tokens_tracked": 6,
  "database": {
    "writes_successful": 54,
    "writes_failed": 0,
    "success_rate": "100.0%"
  }
}
```

---

## 📈 Method 2: View Price History (Charts)

### Get Historical Data
```bash
# Get last 10 minutes of EGLD prices (1-minute candles)
curl "http://localhost:8000/api/xexchange/history/EGLD-000000?interval=1m&limit=10"

# Get last hour of WEGLD prices
curl "http://localhost:8000/api/xexchange/history/WEGLD-bd4d79?interval=1m&limit=60"

# Get last 24 hours
curl "http://localhost:8000/api/xexchange/history/MEX-455c57?interval=1m&limit=1440"
```

**Available Intervals:**
- `1m` - 1 minute candles
- `5m` - 5 minute candles
- `1h` - 1 hour candles
- `1d` - 1 day candles

**Response format:**
```json
{
  "token_id": "EGLD-000000",
  "interval": "1m",
  "candles": [
    {
      "timestamp": "2025-10-17T23:35:00Z",
      "open": 9.52,
      "high": 9.53,
      "low": 9.52,
      "close": 9.53,
      "volume": 0
    }
  ]
}
```

---

## 💲 Method 3: Current Prices (Real-time)

### Get Latest Price
```bash
# EGLD price
curl http://localhost:8000/api/xexchange/price/EGLD-000000

# WEGLD price
curl http://localhost:8000/api/xexchange/price/WEGLD-bd4d79

# MEX price
curl http://localhost:8000/api/xexchange/price/MEX-455c57
```

**Response:**
```json
{
  "token_id": "EGLD-000000",
  "price_usd": 9.53,
  "timestamp": "2025-10-17T23:36:05Z",
  "source": "xExchange"
}
```

---

## 🗄️ Method 4: Direct Database Queries (Most Powerful)

### Connection String
```bash
psql "postgresql://hyperyield_admin:NxQVhRf9ozrEB0vQ9xh7@hyperyield-db-dev.c6xa8aeysdrv.us-east-1.rds.amazonaws.com:5432/hyperyield"
```

### Quick Queries

**1. Latest 20 prices:**
```sql
SELECT
    token_id,
    ROUND(price_usd::numeric, 6) as price,
    TO_CHAR(timestamp, 'HH24:MI:SS') as time
FROM token_price_history
ORDER BY timestamp DESC
LIMIT 20;
```

**2. Summary per token:**
```sql
SELECT
    token_id,
    COUNT(*) as total_points,
    ROUND(MIN(price_usd)::numeric, 4) as min_price,
    ROUND(MAX(price_usd)::numeric, 4) as max_price,
    ROUND(AVG(price_usd)::numeric, 4) as avg_price,
    TO_CHAR(MIN(timestamp), 'Mon DD HH24:MI') as started,
    TO_CHAR(MAX(timestamp), 'Mon DD HH24:MI') as latest
FROM token_price_history
GROUP BY token_id
ORDER BY token_id;
```

**3. Overall statistics:**
```sql
SELECT
    COUNT(*) as total_points,
    COUNT(DISTINCT token_id) as tokens,
    TO_CHAR(MIN(timestamp), 'YYYY-MM-DD HH24:MI:SS') as first_data,
    TO_CHAR(MAX(timestamp), 'YYYY-MM-DD HH24:MI:SS') as latest_data,
    EXTRACT(EPOCH FROM (MAX(timestamp) - MIN(timestamp)))/60 as minutes_collected
FROM token_price_history;
```

**4. Price changes (last 10 collections):**
```sql
WITH ranked_prices AS (
    SELECT
        token_id,
        price_usd,
        timestamp,
        LAG(price_usd) OVER (PARTITION BY token_id ORDER BY timestamp) as prev_price,
        ROW_NUMBER() OVER (PARTITION BY token_id ORDER BY timestamp DESC) as rn
    FROM token_price_history
)
SELECT
    token_id,
    ROUND(price_usd::numeric, 6) as current_price,
    ROUND(prev_price::numeric, 6) as previous_price,
    ROUND(((price_usd - prev_price) / prev_price * 100)::numeric, 2) as change_percent,
    TO_CHAR(timestamp, 'HH24:MI:SS') as time
FROM ranked_prices
WHERE rn <= 10 AND prev_price IS NOT NULL
ORDER BY token_id, timestamp DESC;
```

**5. Hourly average prices:**
```sql
SELECT
    token_id,
    DATE_TRUNC('hour', timestamp) as hour,
    COUNT(*) as data_points,
    ROUND(AVG(price_usd)::numeric, 6) as avg_price,
    ROUND(MIN(price_usd)::numeric, 6) as min_price,
    ROUND(MAX(price_usd)::numeric, 6) as max_price
FROM token_price_history
GROUP BY token_id, DATE_TRUNC('hour', timestamp)
ORDER BY hour DESC, token_id;
```

**6. Price volatility (standard deviation):**
```sql
SELECT
    token_id,
    COUNT(*) as points,
    ROUND(AVG(price_usd)::numeric, 6) as avg_price,
    ROUND(STDDEV(price_usd)::numeric, 8) as std_dev,
    ROUND((STDDEV(price_usd) / AVG(price_usd) * 100)::numeric, 2) as volatility_percent
FROM token_price_history
GROUP BY token_id
ORDER BY volatility_percent DESC;
```

---

## 📱 Method 5: One-Line Quick Checks

### Quick Commands (Copy & Paste)

**Total data points:**
```bash
psql "postgresql://hyperyield_admin:NxQVhRf9ozrEB0vQ9xh7@hyperyield-db-dev.c6xa8aeysdrv.us-east-1.rds.amazonaws.com:5432/hyperyield" -c "SELECT COUNT(*) FROM token_price_history;"
```

**Latest prices:**
```bash
psql "postgresql://hyperyield_admin:NxQVhRf9ozrEB0vQ9xh7@hyperyield-db-dev.c6xa8aeysdrv.us-east-1.rds.amazonaws.com:5432/hyperyield" -c "SELECT token_id, ROUND(price_usd::numeric, 4) as price FROM token_price_history WHERE timestamp = (SELECT MAX(timestamp) FROM token_price_history);"
```

**Collection progress:**
```bash
psql "postgresql://hyperyield_admin:NxQVhRf9ozrEB0vQ9xh7@hyperyield-db-dev.c6xa8aeysdrv.us-east-1.rds.amazonaws.com:5432/hyperyield" -c "SELECT token_id, COUNT(*) as points FROM token_price_history GROUP BY token_id ORDER BY token_id;"
```

**Time range:**
```bash
psql "postgresql://hyperyield_admin:NxQVhRf9ozrEB0vQ9xh7@hyperyield-db-dev.c6xa8aeysdrv.us-east-1.rds.amazonaws.com:5432/hyperyield" -c "SELECT TO_CHAR(MIN(timestamp), 'YYYY-MM-DD HH24:MI') as started, TO_CHAR(MAX(timestamp), 'YYYY-MM-DD HH24:MI') as latest FROM token_price_history;"
```

---

## 🔄 Method 6: Continuous Monitoring

### Watch Collection in Real-Time

**Monitor status every 10 seconds:**
```bash
watch -n 10 'curl -s http://localhost:8000/api/xexchange/collector/status | python3 -m json.tool'
```

**Monitor database growth:**
```bash
watch -n 30 'psql "postgresql://hyperyield_admin:NxQVhRf9ozrEB0vQ9xh7@hyperyield-db-dev.c6xa8aeysdrv.us-east-1.rds.amazonaws.com:5432/hyperyield" -c "SELECT COUNT(*) as total, MAX(timestamp) as latest FROM token_price_history;"'
```

**Monitor latest prices:**
```bash
watch -n 60 'psql "postgresql://hyperyield_admin:NxQVhRf9ozrEB0vQ9xh7@hyperyield-db-dev.c6xa8aeysdrv.us-east-1.rds.amazonaws.com:5432/hyperyield" -c "SELECT token_id, ROUND(price_usd::numeric, 4), TO_CHAR(timestamp, '\''HH24:MI:SS'\'') FROM token_price_history WHERE timestamp > NOW() - INTERVAL '\''2 minutes'\'' ORDER BY timestamp DESC;"'
```

---

## 📊 Method 7: Export Data

### Export to CSV
```bash
# Export all data
psql "postgresql://hyperyield_admin:NxQVhRf9ozrEB0vQ9xh7@hyperyield-db-dev.c6xa8aeysdrv.us-east-1.rds.amazonaws.com:5432/hyperyield" -c "COPY (SELECT * FROM token_price_history ORDER BY timestamp) TO STDOUT WITH CSV HEADER" > price_history.csv

# Export specific token
psql "postgresql://hyperyield_admin:NxQVhRf9ozrEB0vQ9xh7@hyperyield-db-dev.c6xa8aeysdrv.us-east-1.rds.amazonaws.com:5432/hyperyield" -c "COPY (SELECT * FROM token_price_history WHERE token_id = 'EGLD-000000' ORDER BY timestamp) TO STDOUT WITH CSV HEADER" > egld_history.csv

# Export last 24 hours
psql "postgresql://hyperyield_admin:NxQVhRf9ozrEB0vQ9xh7@hyperyield-db-dev.c6xa8aeysdrv.us-east-1.rds.amazonaws.com:5432/hyperyield" -c "COPY (SELECT * FROM token_price_history WHERE timestamp > NOW() - INTERVAL '24 hours' ORDER BY timestamp) TO STDOUT WITH CSV HEADER" > recent_prices.csv
```

### Export to JSON via API
```bash
# Get data and save to file
curl "http://localhost:8000/api/xexchange/history/EGLD-000000?interval=1m&limit=100" > egld_history.json

# Pretty format
curl "http://localhost:8000/api/xexchange/history/EGLD-000000?interval=1m&limit=100" | python3 -m json.tool > egld_history_pretty.json
```

---

## 🎯 Quick Reference Card

| What You Want | Command |
|---------------|---------|
| Check if collecting | `curl http://localhost:8000/api/xexchange/collector/status` |
| Current price | `curl http://localhost:8000/api/xexchange/price/EGLD-000000` |
| Price history | `curl "http://localhost:8000/api/xexchange/history/EGLD-000000?interval=1m&limit=10"` |
| Total data points | `psql "..." -c "SELECT COUNT(*) FROM token_price_history;"` |
| Latest 10 prices | `psql "..." -c "SELECT * FROM token_price_history ORDER BY timestamp DESC LIMIT 10;"` |
| Summary per token | `psql "..." -c "SELECT token_id, COUNT(*) FROM token_price_history GROUP BY token_id;"` |

---

## 💡 Pro Tips

### 1. Create Bash Aliases
Add to your `~/.bashrc` or `~/.zshrc`:

```bash
# Quick database connection
alias hydb='psql "postgresql://hyperyield_admin:NxQVhRf9ozrEB0vQ9xh7@hyperyield-db-dev.c6xa8aeysdrv.us-east-1.rds.amazonaws.com:5432/hyperyield"'

# Quick status check
alias hystatus='curl -s http://localhost:8000/api/xexchange/collector/status | python3 -m json.tool'

# Quick data count
alias hycount='psql "postgresql://hyperyield_admin:NxQVhRf9ozrEB0vQ9xh7@hyperyield-db-dev.c6xa8aeysdrv.us-east-1.rds.amazonaws.com:5432/hyperyield" -c "SELECT token_id, COUNT(*) FROM token_price_history GROUP BY token_id;"'
```

Now just type:
- `hydb` - Connect to database
- `hystatus` - Check status
- `hycount` - Count data points

### 2. Create Saved Queries

Create `~/hyperyield_queries.sql`:
```sql
-- Query 1: Latest prices
\echo '=== Latest Prices ==='
SELECT token_id, ROUND(price_usd::numeric, 6), TO_CHAR(timestamp, 'HH24:MI:SS')
FROM token_price_history
WHERE timestamp = (SELECT MAX(timestamp) FROM token_price_history);

-- Query 2: Summary stats
\echo '\n=== Summary Statistics ==='
SELECT token_id, COUNT(*) as points, ROUND(AVG(price_usd)::numeric, 6) as avg_price
FROM token_price_history
GROUP BY token_id;

-- Query 3: Recent activity
\echo '\n=== Last 10 Minutes ==='
SELECT token_id, ROUND(price_usd::numeric, 6), TO_CHAR(timestamp, 'HH24:MI:SS')
FROM token_price_history
WHERE timestamp > NOW() - INTERVAL '10 minutes'
ORDER BY timestamp DESC;
```

Run with:
```bash
psql "postgresql://..." -f ~/hyperyield_queries.sql
```

### 3. Python Script for Analysis

Create `view_data.py`:
```python
import requests
import pandas as pd

# Get all prices for analysis
def get_price_history(token_id, limit=100):
    url = f"http://localhost:8000/api/xexchange/history/{token_id}"
    params = {"interval": "1m", "limit": limit}
    response = requests.get(url, params=params)
    return response.json()

# Example usage
data = get_price_history("EGLD-000000", limit=50)
df = pd.DataFrame(data['candles'])
print(df.describe())
print(f"\nPrice range: ${df['close'].min():.2f} - ${df['close'].max():.2f}")
print(f"Average: ${df['close'].mean():.2f}")
```

---

## 📈 What to Expect

### After 1 Hour:
- 360 data points (60 per token)
- Enough for 1-minute charts
- Can see price movements

### After 24 Hours:
- 8,640 data points
- Full day of price history
- Can analyze daily patterns

### After 1 Week:
- 60,480 data points
- Weekly trends visible
- Can backtest strategies

### After 1 Month:
- ~260,000 data points
- ~30 MB database size
- Rich dataset for AI training

---

## ✅ Your Current Status

**As of now:**
- ✅ 54 data points collected
- ✅ 6 tokens tracked (EGLD, WEGLD, MEX, USDC, RIDE, UTK)
- ✅ 9 data points per token
- ✅ 100% success rate
- ✅ 0% data loss
- ✅ Started: Oct 17, 2025 at 23:26
- ✅ Latest: Oct 17, 2025 at 23:36
- ✅ Database: AWS RDS PostgreSQL
- ✅ Collection: Every 60 seconds

**Next milestone:** 360 points in ~1 hour (by Oct 18, 00:26)

---

## 🚨 Need Help?

**Check if server is running:**
```bash
curl http://localhost:8000/health
```

**Check if database is accessible:**
```bash
psql "postgresql://..." -c "SELECT 1;"
```

**View recent errors (if any):**
```bash
curl http://localhost:8000/api/xexchange/collector/status | grep -i "failed"
```

**Restart server if needed:**
```bash
lsof -ti:8000 | xargs kill -9
cd /Users/yogeshkawadkar/Desktop/rave/hyperyield/backend
source venv/bin/activate
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 🎉 You're All Set!

You now have multiple ways to view your data:
1. ✅ API endpoints (fastest)
2. ✅ Direct database queries (most powerful)
3. ✅ Real-time monitoring
4. ✅ Data export (CSV/JSON)
5. ✅ Python analysis scripts

**Every 60 seconds, 6 new prices are added to your database permanently!** 🚀
