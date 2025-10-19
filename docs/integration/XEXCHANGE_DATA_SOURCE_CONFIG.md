# xExchange Data Source Configuration Guide

## Overview

The HyperYield backend now supports **two data sources** for xExchange integration:

1. **Real Data** - Fetches live prices from xExchange GraphQL API
2. **Mock Data** - Uses predefined test prices for development/testing

You can easily switch between them using an environment variable!

---

## 🎯 Quick Configuration

### Option 1: Real Data (Production Mode)

Use real-time prices from xExchange GraphQL API.

```bash
# In backend/.env
XEXCHANGE_DATA_SOURCE=real
XEXCHANGE_GRAPHQL_URL=https://graph.xexchange.com/graphql
```

**When to use:**
- ✅ Production deployment
- ✅ Testing with real market data
- ✅ Arbitrage opportunity scanning
- ✅ Real trading simulations

**Behavior:**
1. Queries xExchange GraphQL API for token prices
2. Falls back to MultiversX REST API for EGLD
3. Falls back to mock data if APIs are unavailable
4. Caches results for 30-60 seconds (if Redis available)

---

### Option 2: Mock Data (Development Mode)

Uses hardcoded test prices for reliable testing.

```bash
# In backend/.env
XEXCHANGE_DATA_SOURCE=mock
XEXCHANGE_GRAPHQL_URL=https://graph.xexchange.com/graphql  # Not used, but keep it
```

**When to use:**
- ✅ Local development without internet
- ✅ Unit testing with predictable data
- ✅ UI development
- ✅ Quick prototyping
- ✅ Demo presentations

**Behavior:**
- Instantly returns predefined prices
- No external API calls
- No rate limits or network issues
- Consistent, predictable values

---

## 📊 Mock Data Prices

### Default Token Prices

| Token | Token ID | Mock Price (USD) |
|-------|----------|------------------|
| **EGLD** | EGLD-000000 | $62.45 |
| **MEX** | MEX-455c57 | $0.000034 |
| **USDC** | USDC-c76f1f | $1.00 |
| **WEGLD** | WEGLD-bd4d79 | $62.45 |
| **RIDE** | RIDE-7d18e9 | $0.00123 |
| **UTK** | UTK-2f80e9 | $0.078 |
| **Other** | Any other token | $1.00 (default) |

### Mock Liquidity Pairs

The system generates mock trading pairs for testing:
- EGLD/USDC
- MEX/USDC
- WEGLD/USDC
- EGLD/MEX
- RIDE/USDC
- UTK/USDC

Each pair has automatically calculated:
- Exchange rate (based on mock prices)
- TVL: $1M - $6M (deterministic random)
- 24h Volume: $100K - $600K (deterministic random)

---

## 🔄 How to Switch Modes

### Method 1: Environment Variable (Recommended)

```bash
# Edit backend/.env file
nano hyperyield/backend/.env

# Change this line:
XEXCHANGE_DATA_SOURCE=real   # For production
# or
XEXCHANGE_DATA_SOURCE=mock   # For development
```

Then restart the backend server:
```bash
# The server will auto-reload if using --reload flag
# Otherwise restart manually:
cd hyperyield/backend
source venv/bin/activate  # or .venv/bin/activate
uvicorn src.main:app --reload
```

---

### Method 2: Docker Environment Variable

```yaml
# docker-compose.yml
services:
  backend:
    environment:
      - XEXCHANGE_DATA_SOURCE=real  # or "mock"
```

---

### Method 3: Command Line Override

```bash
XEXCHANGE_DATA_SOURCE=mock uvicorn src.main:app --reload
```

---

## 🧪 Testing Both Modes

### Test Mock Data Mode

```bash
# 1. Set environment variable
echo "XEXCHANGE_DATA_SOURCE=mock" >> hyperyield/backend/.env

# 2. Restart server (if needed)

# 3. Test endpoints
curl http://localhost:8000/api/xexchange/price/EGLD-000000
# Expected: {"token_id":"EGLD-000000","price":62.45,"currency":"USD","source":"mock_data"}

curl http://localhost:8000/api/xexchange/price/MEX-455c57
# Expected: {"token_id":"MEX-455c57","price":0.000034,"currency":"USD","source":"mock_data"}
```

---

### Test Real Data Mode

```bash
# 1. Set environment variable
echo "XEXCHANGE_DATA_SOURCE=real" >> hyperyield/backend/.env

# 2. Restart server (if needed)

# 3. Test endpoints
curl http://localhost:8000/api/xexchange/price/EGLD-000000
# Expected: {"token_id":"EGLD-000000","price":<real_price>,"currency":"USD","source":"xExchange API"}

curl http://localhost:8000/api/xexchange/pair/EGLD-000000/USDC-c76f1f
# Expected: Real-time liquidity pool data from xExchange
```

---

## 📝 Service Implementation

### Code Location

All xExchange logic is in:
```
backend/src/services/xexchange_service.py
```

### Data Source Check

```python
class XExchangeService:
    def __init__(self):
        self.data_source = settings.xexchange_data_source  # "real" or "mock"

    async def get_token_price(self, token_id: str) -> Decimal:
        # Use mock data if configured
        if self.data_source == "mock":
            return self._get_mock_price(token_id)

        # Otherwise, try real API calls
        try:
            # 1. Try xExchange GraphQL
            data = await self._graphql_query(...)
            # 2. Try MultiversX REST API (EGLD only)
            # 3. Fallback to mock data on failure
        except:
            return self._get_mock_price(token_id)
```

---

## 🎛️ Configuration Settings

### All Available Environment Variables

```bash
# xExchange Configuration
XEXCHANGE_GRAPHQL_URL=https://graph.xexchange.com/graphql
XEXCHANGE_DATA_SOURCE=real  # Options: "real" or "mock"

# MultiversX Network (affects API endpoints)
MULTIVERSX_NETWORK=mainnet  # Options: mainnet, devnet, testnet
MULTIVERSX_API_URL=https://api.multiversx.com  # For mainnet
# OR
MULTIVERSX_API_URL=https://devnet-api.multiversx.com  # For devnet

# Cache Configuration (optional, improves performance)
REDIS_URL=redis://localhost:6379
```

---

## 🔍 Verification

### Check Current Mode

View logs when server starts:

```bash
# Mock mode:
{"event":"Using mock data for token price","token":"EGLD-000000","level":"info"}

# Real mode:
{"event":"Token price fetched from GraphQL","token":"EGLD-000000","price":48.23,"level":"info"}
```

### Test Endpoints

```bash
# Health check
curl http://localhost:8000/health

# Token price (check source in response)
curl http://localhost:8000/api/xexchange/price/EGLD-000000 | jq '.source'
# Returns: "mock_data" or "xExchange API"

# All pairs (mock returns 6 pairs, real returns up to 100)
curl http://localhost:8000/api/xexchange/pairs?limit=10 | jq 'length'

# Market overview
curl http://localhost:8000/api/xexchange/market/overview | jq '.total_tvl_usd'
```

---

## ⚠️ Important Notes

### 1. Automatic Fallback

Even in "real" mode, the system **automatically falls back** to mock data if:
- xExchange GraphQL API is down
- Network connection fails
- API returns errors
- Rate limits are hit

This ensures **your application never crashes** due to external API issues!

### 2. Cache Behavior

- **Real mode**: Results cached for 30-60 seconds (if Redis available)
- **Mock mode**: No caching (instant responses)

### 3. Frontend Impact

The frontend automatically uses whatever data source is configured on the backend. No frontend changes needed when switching modes!

### 4. GraphQL Query Issues

**Current Status**: xExchange GraphQL queries return 400 errors due to query structure. The system gracefully falls back to mock data.

**Planned Fix**: GraphQL query schema needs adjustment to match xExchange API spec.

---

## 🚀 Production Checklist

Before deploying to production with real data:

- [ ] Set `XEXCHANGE_DATA_SOURCE=real`
- [ ] Set `MULTIVERSX_NETWORK=mainnet`
- [ ] Update `MULTIVERSX_API_URL` to mainnet endpoint
- [ ] Configure Redis for caching (recommended)
- [ ] Test all endpoints with real data
- [ ] Monitor API rate limits
- [ ] Set up error alerting
- [ ] Enable logging for API failures

---

## 📊 API Endpoint Behavior

| Endpoint | Mock Mode | Real Mode | Fallback |
|----------|-----------|-----------|----------|
| `/api/xexchange/price/{token}` | Instant mock price | GraphQL → REST → Mock | Mock on failure |
| `/api/xexchange/pair/{base}/{quote}` | Mock pair data | GraphQL → Mock | Mock on failure |
| `/api/xexchange/pairs` | 6 mock pairs | Up to 100 real pairs | Mock on failure |
| `/api/xexchange/market/overview` | Mock stats | Real aggregated stats | Mock on failure |
| `/api/xexchange/arbitrage/{token}` | Mock opportunities | Real price differences | Empty on failure |
| `/api/xexchange/history/{token}` | 404 (not implemented) | 404 (not implemented) | N/A |

---

## 🎯 Best Practices

### For Development
```bash
XEXCHANGE_DATA_SOURCE=mock  # Fast, reliable, no API limits
```

### For Staging/Testing
```bash
XEXCHANGE_DATA_SOURCE=real  # Test with real data before production
```

### For Production
```bash
XEXCHANGE_DATA_SOURCE=real  # Live prices for users
REDIS_URL=redis://redis:6379  # Enable caching
```

---

## 📞 Need Help?

- **Configuration Issues**: Check [backend/.env.example](../hyperyield/backend/.env.example)
- **API Errors**: Check logs at `hyperyield/backend/logs/`
- **GraphQL Issues**: See [MULTIVERSX_API_COMPARISON.md](./MULTIVERSX_API_COMPARISON.md)
- **Frontend Integration**: See [XEXCHANGE_FRONTEND_INTEGRATION.md](./XEXCHANGE_FRONTEND_INTEGRATION.md)

---

## ✅ Summary

| Feature | Value |
|---------|-------|
| **Configuration** | Single environment variable (`XEXCHANGE_DATA_SOURCE`) |
| **Modes** | `real` or `mock` |
| **Fallback** | Automatic mock data on failure |
| **Frontend Changes** | None required |
| **Restart Required** | Yes (or use `--reload` flag) |
| **Cache Support** | Yes (Redis, optional) |
| **Error Handling** | Graceful degradation |

**You're all set!** Switch between modes anytime by changing `XEXCHANGE_DATA_SOURCE` in your `.env` file. 🚀
