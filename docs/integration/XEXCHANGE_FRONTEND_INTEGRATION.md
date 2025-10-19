# xExchange Frontend Integration - Complete Guide

## Overview

This document describes the complete xExchange integration for the HyperYield Next.js frontend, including real-time price charts, trading interface, portfolio dashboard, and arbitrage opportunities.

## Architecture

### Frontend Components

```
frontend/src/
├── lib/
│   └── xexchange-client.ts          # API client for xExchange backend
├── hooks/
│   └── useXExchange.ts              # React hooks for data fetching
├── components/xexchange/
│   ├── PriceChart.tsx               # Real-time price charts
│   ├── TradingInterface.tsx         # Token swap interface
│   ├── PortfolioDashboard.tsx       # Portfolio overview
│   ├── MarketOverview.tsx           # Market statistics
│   ├── ArbitrageOpportunities.tsx   # Arbitrage scanner
│   └── PairSelector.tsx             # Liquidity pool selector
└── app/dashboard/trading/
    └── page.tsx                     # Main trading page
```

### Backend API Routes

```
backend/src/api/xexchange.py
├── GET  /api/xexchange/price/{token_id}
├── GET  /api/xexchange/pair/{base}/{quote}
├── GET  /api/xexchange/pairs
├── GET  /api/xexchange/pairs/token/{token_id}
├── GET  /api/xexchange/pairs/popular
├── GET  /api/xexchange/market/overview
├── GET  /api/xexchange/arbitrage/{token_id}
├── GET  /api/xexchange/history/{token_id}
├── POST /api/xexchange/price-impact
└── GET  /api/xexchange/search/tokens
```

## Features Implemented

### 1. **Real-Time Price Charts** ✅

- **Component**: `PriceChart.tsx`
- **Features**:
  - Multiple time intervals (1m, 5m, 15m, 1h, 4h, 1d)
  - Area chart with gradient fill
  - High/Low/Average price display
  - Real-time price updates
  - Responsive design with Recharts

**Usage**:
```tsx
import { PriceChart } from '@/components/xexchange/PriceChart';

<PriceChart tokenId="EGLD-000000" tokenSymbol="EGLD" />
```

### 2. **Trading Interface** ✅

- **Component**: `TradingInterface.tsx`
- **Features**:
  - Token swap interface
  - Auto-calculated exchange rates
  - Slippage tolerance settings
  - Price impact calculation
  - Liquidity pool information
  - Token pair selection

**Usage**:
```tsx
import { TradingInterface } from '@/components/xexchange/TradingInterface';

<TradingInterface onTrade={(from, to, amount) => {
  // Handle trade execution
}} />
```

### 3. **Portfolio Dashboard** ✅

- **Component**: `PortfolioDashboard.tsx`
- **Features**:
  - Token holdings overview
  - Real-time value updates
  - Profit/Loss tracking
  - 24h price changes
  - Portfolio performance metrics

**Usage**:
```tsx
import { PortfolioDashboard } from '@/components/xexchange/PortfolioDashboard';

<PortfolioDashboard holdings={userHoldings} />
```

### 4. **Market Overview** ✅

- **Component**: `MarketOverview.tsx`
- **Features**:
  - Total TVL across all pairs
  - 24h trading volume
  - Active pairs count
  - Top liquidity pools
  - Real-time updates

**Usage**:
```tsx
import { MarketOverview } from '@/components/xexchange/MarketOverview';

<MarketOverview />
```

### 5. **Arbitrage Opportunities** ✅

- **Component**: `ArbitrageOpportunities.tsx`
- **Features**:
  - Real-time arbitrage scanning
  - Profit percentage calculation
  - Gas cost estimation
  - Buy/Sell pair comparison
  - Configurable minimum profit threshold

**Usage**:
```tsx
import { ArbitrageOpportunities } from '@/components/xexchange/ArbitrageOpportunities';

<ArbitrageOpportunities />
```

### 6. **Pair Selector** ✅

- **Component**: `PairSelector.tsx`
- **Features**:
  - Search by token or address
  - Sort by TVL or volume
  - Liquidity pool details
  - Real-time pair data

**Usage**:
```tsx
import { PairSelector } from '@/components/xexchange/PairSelector';

<PairSelector onSelectPair={(pair) => {
  // Handle pair selection
}} />
```

## React Hooks

### Available Hooks

#### `useTokenPrice(tokenId, refreshInterval)`
Get real-time token price with auto-refresh.

```tsx
const { price, loading, error } = useTokenPrice('EGLD-000000', 30000);
```

#### `usePairData(baseToken, quoteToken)`
Fetch trading pair data.

```tsx
const { pair, loading, error, refresh } = usePairData('EGLD-000000', 'MEX-455c57');
```

#### `useMarketOverview(refreshInterval)`
Get overall market statistics.

```tsx
const { overview, loading, error } = useMarketOverview(60000);
```

#### `useAllPairs(limit)`
Fetch all trading pairs sorted by liquidity.

```tsx
const { pairs, loading, error, refresh } = useAllPairs(50);
```

#### `useArbitrageOpportunities(tokenId, minProfitPercent, refreshInterval)`
Find arbitrage opportunities.

```tsx
const { opportunities, loading, error } = useArbitrageOpportunities('EGLD-000000', 1.0, 30000);
```

#### `usePriceHistory(tokenId, interval, limit)`
Get price history for charts.

```tsx
const { history, loading, error, refresh } = usePriceHistory('EGLD-000000', '1h', 100);
```

#### `useRealtimePrice(tokenId, intervalMs)`
Real-time price updates with change tracking.

```tsx
const { price, previousPrice, priceChange, error } = useRealtimePrice('EGLD-000000', 5000);
```

## API Client

The `xexchangeClient` provides typed methods for all xExchange endpoints:

```typescript
import { xexchangeClient } from '@/lib/xexchange-client';

// Get token price
const price = await xexchangeClient.getTokenPrice('EGLD-000000');

// Get pair data
const pair = await xexchangeClient.getPairData('EGLD-000000', 'MEX-455c57');

// Get all pairs
const pairs = await xexchangeClient.getAllPairs(50);

// Find arbitrage opportunities
const opportunities = await xexchangeClient.findArbitrageOpportunities('EGLD-000000', 1.0);

// Get price history
const history = await xexchangeClient.getPriceHistory('EGLD-000000', '1h', 100);

// Calculate price impact
const impact = await xexchangeClient.calculatePriceImpact(pairAddress, amount, tokenIn);

// Search tokens
const tokens = await xexchangeClient.searchTokens('EGLD');
```

## Trading Page

The main trading page at `/dashboard/trading` integrates all components:

**Features**:
- Tabbed interface (Trade, Portfolio, Markets, Arbitrage, Pairs)
- Responsive layout
- Real-time data updates
- Wallet connection (ready for integration)
- AI agent integration (ready for implementation)

**Navigation**:
Added to dashboard navigation menu at [layout.tsx:67](../hyperyield/frontend/src/app/dashboard/layout.tsx#L67)

## Environment Variables

Add to `.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Next Steps

### 1. **WebSocket Integration** (Future Enhancement)
Replace polling with WebSocket for true real-time updates:

```typescript
// lib/websocket-client.ts
class XExchangeWebSocket {
  subscribe(tokenId: string, callback: (price: number) => void) {
    // WebSocket implementation
  }
}
```

### 2. **MultiversX Wallet Integration**
Connect to MultiversX wallets for actual trading:

```typescript
import { DappProvider } from '@multiversx/sdk-dapp/wrappers';

// Wrap app with DappProvider
// Implement wallet connection
// Enable transaction signing
```

### 3. **Transaction Execution**
Implement actual swap transactions:

```typescript
async function executeSwap(from: string, to: string, amount: number) {
  // 1. Build transaction
  // 2. Sign with wallet
  // 3. Broadcast to network
  // 4. Monitor status
}
```

### 4. **Historical Data Storage**
Store price history in database for better charting:

```sql
CREATE TABLE price_history (
  token_id VARCHAR(50),
  timestamp TIMESTAMP,
  price DECIMAL(20, 8),
  volume DECIMAL(20, 8)
);
```

### 5. **Advanced Charting**
Add more chart types:
- Candlestick charts
- Volume charts
- Multi-token comparison
- Technical indicators (RSI, MACD, etc.)

### 6. **AI Agent Integration**
Connect trading interface with AI agents:
- Auto-execute arbitrage opportunities
- DCA strategy automation
- Grid trading bots
- Portfolio rebalancing

## Testing

### Run Frontend
```bash
cd hyperyield/frontend
npm run dev
```

### Run Backend
```bash
cd hyperyield/backend
python -m uvicorn src.main:app --reload
```

### Access Trading Page
Navigate to: `http://localhost:3000/dashboard/trading`

## Performance Optimizations

1. **Data Caching**: Backend uses Redis for 30s price cache
2. **Polling Intervals**: Configurable refresh rates per component
3. **Lazy Loading**: Charts load on demand
4. **Memoization**: React hooks use useMemo for expensive calculations
5. **Debouncing**: Search inputs debounced to reduce API calls

## Security Considerations

1. **API Authentication**: All endpoints require Bearer token
2. **Rate Limiting**: Implement on backend to prevent abuse
3. **Input Validation**: All user inputs validated
4. **CORS**: Configured for production domains
5. **Transaction Signing**: Done client-side with user's private key

## Dependencies Used

### Frontend
- `recharts` - Charting library
- `date-fns` - Date formatting
- `lucide-react` - Icons
- `@radix-ui/*` - UI components
- `zustand` - State management

### Backend
- `httpx` - HTTP client
- `structlog` - Structured logging
- `redis` - Caching
- `fastapi` - Web framework

## Support & Documentation

- MultiversX Docs: https://docs.multiversx.com
- xExchange API: https://graph.xexchange.com/graphql
- GraphQL Playground: https://graph.xexchange.com

---

**Status**: ✅ Complete and Ready for Testing

All components are implemented and integrated. The system is ready for:
1. Manual testing with the UI
2. MultiversX wallet integration
3. AI agent automation
4. Production deployment
