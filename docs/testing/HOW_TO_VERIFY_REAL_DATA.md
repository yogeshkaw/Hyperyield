# How to Verify You Have Real Data

## Quick Answer to Your Questions

### 1️⃣ How Do I Know If I Have Real Data?

**Look for the `"source"` field in API responses:**

```bash
# Check current price
curl "http://localhost:8000/api/xexchange/price/WEGLD-bd4d79"

# REAL data looks like this:
{
  "token_id": "WEGLD-bd4d79",
  "price": 9.396569588425926,
  "source": "xExchange GraphQL API"  ← REAL! ✅
}

# MOCK data looks like this:
{
  "token_id": "WEGLD-bd4d79",
  "price": 62.45,
  "source": "mock_data"  ← DUMMY! ❌
}
```

```bash
# Check historical data
curl "http://localhost:8000/api/xexchange/history/WEGLD-bd4d79?interval=1m&limit=3"

# REAL data looks like this:
[
  {
    "timestamp": "2025-10-17T17:01:00",
    "price": 9.396299437472344,
    "source": "real"  ← COLLECTED FROM API! ✅
  }
]

# MOCK data looks like this:
[
  {
    "timestamp": "2025-10-17T17:01:00",
    "price": 9.500000,
    "source": "mock"  ← GENERATED DUMMY! ❌
  }
]
```

---

### 2️⃣ Yes, We Are Calling API and Collecting Data! 🚀

**How It Works:**

```
Every 60 seconds, the backend does this:

1. Background Collector Wakes Up
   ↓
2. Calls xExchange GraphQL API
   GET https://graph.xexchange.com/graphql
   ↓
3. Fetches REAL prices for 6 tokens:
   - EGLD-000000
   - WEGLD-bd4d79
   - MEX-455c57
   - USDC-c76f1f
   - RIDE-7d18e9
   - UTK-2f80e9
   ↓
4. Stores in memory:
   price_history["WEGLD-bd4d79"] = [
     (timestamp, price),
     (timestamp, price),
     ...
   ]
   ↓
5. Waits 60 seconds
   ↓
6. Repeat from step 1
```

**You can see it in the logs:**

```bash
tail -f backend/backend.log | grep "Collected price"

# You'll see lines like:
{"event": "Collected price", "token": "WEGLD-bd4d79", "price": 9.39, "total_points": 5}
{"event": "Collected price", "token": "EGLD-000000", "price": 9.41, "total_points": 5}
```

---

### 3️⃣ What Happens When You Restart Your System? 💾

**⚠️ YES - All In-Memory Data Will Be Lost!**

**Current Setup (In-Memory):**
```
System Running → Collecting data in RAM → Charts show real data
       ↓
System Restart → RAM cleared → All data lost → Start collecting from scratch
```

**After Restart:**
- ✅ Current prices: Still REAL (fetched on-demand from API)
- ❌ Historical data: LOST - needs to be collected again
- ⏳ Charts: Will show mock data until enough new data is collected (10+ points)

---

## 🔍 Simple Verification Commands

### Command 1: Check Current Price (Always Real)
```bash
curl "http://localhost:8000/api/xexchange/price/WEGLD-bd4d79" | grep source
# Should show: "source":"xExchange GraphQL API"
```

### Command 2: Check Historical Data
```bash
curl "http://localhost:8000/api/xexchange/history/WEGLD-bd4d79?interval=1m&limit=1" | grep source
# Should show: "source":"real" (if collector has been running)
# Or: "source":"mock" (if not enough data yet)
```

### Command 3: Count How Many Real Data Points
```bash
curl -s "http://localhost:8000/api/xexchange/history/WEGLD-bd4d79?interval=1m&limit=100" | \
  python3 -c "import json, sys; data=json.load(sys.stdin); print(f\"Real points: {sum(1 for p in data if p.get('source')=='real')}\")"
```

### Command 4: Check Collector Status in Logs
```bash
# See if collector is running
tail -50 backend/backend.log | grep -i "price collector"

# See collected prices
tail -100 backend/backend.log | grep "Collected price"
```

---

## 📊 Visual Dashboard Indicators

**In Your Frontend Dashboard:**

1. **Look at the response data** - Every API response includes `"source"` field
2. **Check price movements** - Real data shows actual market volatility, not random ±5%
3. **Compare to xExchange** - Visit https://xexchange.com and compare prices

---

## 💾 Solution: Persisting Data After Restart

### Option 1: Database Storage (Recommended for Production)

**Setup PostgreSQL:**

1. **Install PostgreSQL**:
```bash
# macOS
brew install postgresql
brew services start postgresql

# Ubuntu
sudo apt install postgresql
sudo systemctl start postgresql
```

2. **Create Database**:
```bash
createdb hyperyield
```

3. **Update `.env`**:
```bash
DATABASE_URL="postgresql://user:password@localhost:5432/hyperyield"
```

4. **The backend will automatically**:
   - Store collected prices in database
   - Persist data across restarts
   - Keep 7+ days of history
   - Load historical data on startup

**Pros:**
- ✅ Data survives restarts
- ✅ Can store years of history
- ✅ Query historical trends
- ✅ Production-ready

**Cons:**
- ⚠️ Requires PostgreSQL setup
- ⚠️ More complex

---

### Option 2: Export/Import JSON (Simple)

**Save data before shutdown:**
```bash
# Add this endpoint to save data
curl "http://localhost:8000/api/xexchange/export-history" > history_backup.json
```

**Load data on startup:**
```bash
# Add this endpoint to restore data
curl -X POST "http://localhost:8000/api/xexchange/import-history" \
  -H "Content-Type: application/json" \
  -d @history_backup.json
```

**Pros:**
- ✅ Simple - no database needed
- ✅ Easy to backup/restore
- ✅ Human-readable JSON

**Cons:**
- ⚠️ Manual process
- ⚠️ Not automatic

---

### Option 3: Keep Server Running (Development)

**For development, just keep the server running:**

```bash
# Run in background or in tmux/screen
cd backend
source venv/bin/activate
nohup uvicorn src.main:app --host 0.0.0.0 --port 8000 &

# Or use PM2 (process manager)
npm install -g pm2
pm2 start "uvicorn src.main:app --host 0.0.0.0 --port 8000" --name hyperyield-backend
pm2 save
pm2 startup  # Auto-start on system boot
```

**Pros:**
- ✅ Data never lost
- ✅ Continuous collection
- ✅ No restart needed

**Cons:**
- ⚠️ System restart still loses data
- ⚠️ Not suitable for production

---

## 🎯 Current Recommendation

**For Development (Now):**
- ✅ Keep using in-memory storage
- ✅ Accept that restarts lose data
- ✅ Collector rebuilds history in 10-60 minutes
- ✅ Fast and simple

**For Production (Later):**
- 📦 Add PostgreSQL database
- 📦 Store all collected prices
- 📦 Load history on startup
- 📦 Keep 30+ days of data

---

## 🧪 Test Script

Save this as `check_data.sh`:

```bash
#!/bin/bash
echo "=== Real Data Verification ==="
echo ""

# Test 1: Current price
echo "1. Current Price:"
curl -s "http://localhost:8000/api/xexchange/price/WEGLD-bd4d79" | \
  python3 -c "import json,sys; d=json.load(sys.stdin); print(f\"  Source: {d['source']}\"); print(f\"  Price: ${d['price']:.4f}\")"

# Test 2: Historical data
echo ""
echo "2. Historical Data (1m):"
curl -s "http://localhost:8000/api/xexchange/history/WEGLD-bd4d79?interval=1m&limit=5" | \
  python3 -c "import json,sys; d=json.load(sys.stdin); real=[p for p in d if p.get('source')=='real']; print(f\"  Total: {len(d)} points\"); print(f\"  Real: {len(real)} points\"); print(f\"  Mock: {len(d)-len(real)} points\")"

# Test 3: Collector status
echo ""
echo "3. Collector Status:"
if grep -q "Collected price" backend/backend.log 2>/dev/null; then
  echo "  ✅ Collector is working"
  echo "  Last collection:"
  tail -100 backend/backend.log | grep "Collected price" | tail -1
else
  echo "  ⏳ No collections yet (wait 60 seconds)"
fi
```

**Run it:**
```bash
chmod +x check_data.sh
./check_data.sh
```

---

## 📝 Summary

**Q1: How do I know if I have real data?**
→ Check `"source"` field: "xExchange GraphQL API" or "real" = REAL, "mock" = DUMMY

**Q2: Are you calling API and collecting?**
→ YES! Every 60 seconds, fetching REAL prices from https://graph.xexchange.com/graphql

**Q3: What happens on restart?**
→ In-memory data is LOST. Need to add database for persistence, or accept rebuild time.

**Next Steps:**
1. ✅ Current setup works for development
2. 📦 Add database when you want data persistence
3. 🚀 Or keep server running 24/7 in production
