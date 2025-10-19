# Quick Start Guide

Get HyperYield running in 5 minutes.

## Prerequisites

- Python 3.9+
- Node.js 18+
- npm or yarn

## Step 1: Start Backend

```bash
cd hyperyield/backend
python3 -m uvicorn src.main:app --host 0.0.0.0 --port 8000
```

Backend will be available at: http://localhost:8000

## Step 2: Load Historical Data (First Time Only)

In a separate terminal:

```bash
cd hyperyield/backend
python3 -c "
import asyncio, sys
sys.path.insert(0, 'src')
async def load():
    from services.coingecko_loader import load_historical_data
    await load_historical_data(days=30)
asyncio.run(load())
"
```

This takes ~40 seconds and loads 30 days of price data for all tokens.

## Step 3: Start Frontend

```bash
cd hyperyield/frontend
npm install
npm run dev
```

Frontend will be available at: http://localhost:3000

## Step 4: Test It Works

### Check Historical Data
```bash
curl 'http://localhost:8000/api/xexchange/history/EGLD-000000?interval=1d&limit=31'
```

Should return 31 data points.

### Check Trading Strategies
```bash
curl http://localhost:8000/api/demo/agents/strategies
```

Should return 4 strategies (DCA, Grid, Arbitrage, Yield Optimizer).

## Step 5: Use the App

1. **Open** http://localhost:3000
2. **View Charts** - Click "1M" button to see 30 days of data
3. **Create Agent** - Go to AI Agents section
4. **Execute Trade** - Go to Trading section

## Troubleshooting

### Backend won't start
- Check Python version: `python3 --version` (need 3.9+)
- Install dependencies: `pip install -r requirements.txt`

### Historical data not loading
- Ensure backend is running
- Check you're in the backend directory
- Wait for the full 40 seconds

### Frontend won't start
- Check Node version: `node --version` (need 18+)
- Delete node_modules: `rm -rf node_modules`
- Reinstall: `npm install`

### No data in charts
- Check backend is running
- Load historical data (Step 2)
- Refresh the frontend page

## Next Steps

- Read [README.md](README.md) for full documentation
- Check [TRADING_TEST_RESULTS.md](TRADING_TEST_RESULTS.md) for test results
- See [HISTORICAL_DATA_WORKING.md](HISTORICAL_DATA_WORKING.md) for data details

**You're all set!** 🎉
