# Real vs Mock Data - Understanding What You're Seeing

## 🎯 Current Status: MOCK DATA (Testing Mode)

**Yes, you are correct!** The data you're seeing right now is **NOT real** - it's mock/fake data for testing purposes.

---

## 📊 What You're Currently Seeing

### Mock Prices (Fake):
```
EGLD: $62.45 (hardcoded)
MEX: $0.000034 (hardcoded)
USDC: $1.00 (hardcoded)
```

### Why Mock Data?
The xExchange GraphQL API requires proper configuration and authentication, which isn't set up yet. So the backend falls back to mock prices for testing.

---

## 🔴 How to Get REAL Data

There are **3 ways** to get real live data from MultiversX:

---

### **Option 1: Fix xExchange GraphQL API** (Best - Real Trading Data)

#### Step 1: Update GraphQL Configuration

Edit `backend/src/services/xexchange_service.py`:

```python
class XExchangeService:
    def __init__(self):
        # Use the CORRECT GraphQL endpoint
        self.graphql_url = "https://graph.xexchange.com/graphql"
        self.api_url = "https://api.multiversx.com"

        # Add proper headers
        self.client = httpx.AsyncClient(
            timeout=30.0,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
        )
```

#### Step 2: Fix GraphQL Queries

The xExchange GraphQL API has specific query formats. Update the queries:

```python
async def get_token_price(self, token_id: str) -> Optional[Decimal]:
    """Get real price from xExchange GraphQL."""

    # Correct GraphQL query for xExchange
    query = """
    query {
      pair(address: "erd1qqqqqqqqqqqqqpgqhe8t5jewej70zupmh44jurgn29psua5l2jps3ntjj3") {
        firstToken {
          name
          symbol
          priceUSD
        }
        secondToken {
          name
          symbol
          priceUSD
        }
      }
    }
    """

    try:
        response = await self.client.post(
            self.graphql_url,
            json={"query": query}
        )

        if response.status_code == 200:
            data = response.json()
            # Parse real price from response
            price = data["data"]["pair"]["firstToken"]["priceUSD"]
            return Decimal(str(price))
    except Exception as e:
        # Fall back to REST API
        return await self._get_rest_api_price(token_id)
```

#### Step 3: Use MultiversX REST API (Fallback)

```python
async def _get_rest_api_price(self, token_id: str) -> Optional[Decimal]:
    """Get real price from MultiversX REST API."""

    # MultiversX API endpoints
    endpoints = [
        f"https://api.multiversx.com/tokens/{token_id}",
        f"https://api.multiversx.com/economics",
    ]

    for endpoint in endpoints:
        try:
            response = await self.client.get(endpoint)
            if response.status_code == 200:
                data = response.json()

                # For EGLD
                if token_id == "EGLD-000000":
                    return Decimal(str(data.get("price", 0)))

                # For other tokens
                return Decimal(str(data.get("price", 0)))
        except:
            continue

    return None
```

---

### **Option 2: Use CoinGecko API** (Easier - Real Market Prices)

This is the **easiest way** to get real prices right now!

#### Step 1: Install Library
```bash
cd backend
pip install pycoingecko
```

#### Step 2: Update Service

```python
# backend/src/services/xexchange_service.py
from pycoingecko import CoinGeckoAPI

class XExchangeService:
    def __init__(self):
        self.cg = CoinGeckoAPI()

    async def get_token_price(self, token_id: str) -> Optional[Decimal]:
        """Get real price from CoinGecko."""

        # Map MultiversX tokens to CoinGecko IDs
        token_map = {
            "EGLD-000000": "elrond-erd-2",
            "MEX-455c57": "xexchange",
            "USDC-c76f1f": "usd-coin",
            "WEGLD-bd4d79": "elrond-erd-2",
        }

        coingecko_id = token_map.get(token_id)
        if not coingecko_id:
            return self._get_mock_price(token_id)

        try:
            # Get real price from CoinGecko
            price_data = self.cg.get_price(
                ids=coingecko_id,
                vs_currencies='usd'
            )

            price = price_data[coingecko_id]['usd']
            logger.info("Real price from CoinGecko",
                       token=token_id,
                       price=price)

            return Decimal(str(price))

        except Exception as e:
            logger.warning("CoinGecko failed, using mock", error=str(e))
            return self._get_mock_price(token_id)
```

#### Step 3: Test It

```bash
# Restart backend
uvicorn src.main:app --reload

# Test real price
curl http://localhost:8000/api/xexchange/price/EGLD-000000

# Should return real price like:
{
  "token_id": "EGLD-000000",
  "price": 48.23,  # Real current price!
  "currency": "USD",
  "source": "CoinGecko"
}
```

---

### **Option 3: Use MultiversX Maiar Exchange API** (Direct)

```python
async def get_token_price(self, token_id: str) -> Optional[Decimal]:
    """Get price directly from Maiar Exchange."""

    # Maiar Exchange API
    url = f"https://graph.maiar.exchange/graphql"

    query = """
    query getTokenPrice($tokenId: String!) {
      tokens(identifiers: [$tokenId]) {
        identifier
        price
        priceUSD
      }
    }
    """

    try:
        response = await self.client.post(
            url,
            json={
                "query": query,
                "variables": {"tokenId": token_id}
            }
        )

        if response.status_code == 200:
            data = response.json()
            price = data["data"]["tokens"][0]["priceUSD"]
            return Decimal(str(price))
    except Exception as e:
        logger.error("Maiar API failed", error=str(e))
        return self._get_mock_price(token_id)
```

---

## 🚀 Quick Fix: Use CoinGecko (Recommended)

This is the **fastest way** to get real data working:

### Step 1: Install
```bash
cd hyperyield/backend
source venv/bin/activate
pip install pycoingecko
```

### Step 2: Update Code

I can update the code for you to use CoinGecko. Just let me know!

### Step 3: Restart
```bash
uvicorn src.main:app --reload
```

### Step 4: Refresh Frontend
```
http://localhost:3000/dashboard/trading
```

**You'll now see REAL prices!** 🎉

---

## 📊 Comparison

| Data Source | Pros | Cons | Setup Time |
|-------------|------|------|------------|
| **Mock Data** (Current) | ✅ Works immediately<br>✅ No API keys<br>✅ Fast | ❌ Not real<br>❌ Static prices | 0 minutes |
| **CoinGecko** | ✅ Real prices<br>✅ Easy setup<br>✅ Free tier<br>✅ Reliable | ⚠️ Rate limits<br>⚠️ Delayed 5-10min | 5 minutes |
| **xExchange API** | ✅ Real-time<br>✅ Most accurate<br>✅ Direct source | ❌ Complex setup<br>❌ Needs auth<br>❌ GraphQL knowledge | 30+ minutes |
| **MultiversX API** | ✅ Official<br>✅ Accurate | ⚠️ Limited tokens<br>⚠️ May need auth | 20 minutes |

---

## 🎯 My Recommendation

### For Testing Right Now:
**Keep mock data** - it works perfectly for UI testing

### For Real Prices:
**Use CoinGecko** - easiest to set up, real market prices

### For Production:
**Use xExchange GraphQL** - most accurate, real-time trading data

---

## ✨ Want Me to Implement Real Data?

I can update the code right now to use **CoinGecko** for real prices. Just say:

**"Yes, add real prices using CoinGecko"**

And I'll:
1. Install pycoingecko
2. Update the service
3. Test with real data
4. Show you real prices in ~5 minutes

---

## 🔍 How to Tell If Data is Real or Mock

Check the API response:

### Mock Data Response:
```json
{
  "token_id": "EGLD-000000",
  "price": 62.45,
  "currency": "USD",
  "source": "mock_data"  ← MOCK!
}
```

### Real Data Response:
```json
{
  "token_id": "EGLD-000000",
  "price": 48.23,
  "currency": "USD",
  "source": "CoinGecko"  ← REAL!
}
```

---

## 💡 Summary

**Current Status**: Using mock/fake data for testing ✅
**Why**: xExchange API not configured yet
**Solution**: Either:
  - Keep mock data (good for testing UI)
  - Add CoinGecko (5 min setup, real prices)
  - Configure xExchange (30 min setup, best accuracy)

**Want real data?** Just ask and I'll implement it! 🚀
