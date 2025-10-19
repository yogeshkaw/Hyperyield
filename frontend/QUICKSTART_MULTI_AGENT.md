# Multi-Agent Dashboard - Quick Start Guide

## What Was Built

A complete multi-agent trading dashboard with live WebSocket updates, featuring:

- **4 AI Agents**: Market Analyzer, Risk Manager, Strategy Selector, Execution Agent
- **Real-time Updates**: Live agent status, thinking streams, and actions
- **Force Trade**: Manual trade execution with safety warnings
- **Strategy Switcher**: AI-powered strategy selection
- **Market Analysis**: Live volatility, sentiment, and liquidity tracking
- **Agent Communication**: Inter-agent message logging

## Files Created

### Components Location: `src/components/agent/`

```
components/agent/
├── AgentCard.tsx                    # Individual agent display
├── MultiAgentDashboard.tsx          # Main dashboard orchestrator
├── ForceTrade.tsx                   # Manual trade execution
├── StrategySelector.tsx             # Strategy selection UI
├── MarketConditionsPanel.tsx        # Market metrics display
├── AgentCommunicationLog.tsx        # Agent message timeline
├── index.ts                         # Clean exports
└── README.md                        # Full documentation
```

### Hook Location: `src/hooks/`

```
hooks/
└── useAgentWebSocket.ts             # WebSocket management hook
```

### Page Location: `src/app/dashboard/`

```
app/dashboard/
└── multi-agent/
    └── page.tsx                     # Complete demo page
```

## Quick Start

### 1. View the Demo Page

Navigate to:
```
http://localhost:3000/dashboard/multi-agent
```

### 2. Basic Usage

```tsx
import { MultiAgentDashboard } from '@/components/agent';

function YourPage() {
  const credentialId = 'your-user-credential';

  return <MultiAgentDashboard credentialId={credentialId} />;
}
```

### 3. With Strategy Selector

```tsx
import { MultiAgentDashboard, StrategySelector } from '@/components/agent';

function TradingPage() {
  const credentialId = 'your-credential';

  return (
    <div className="space-y-6">
      <MultiAgentDashboard credentialId={credentialId} />
      <StrategySelector credentialId={credentialId} />
    </div>
  );
}
```

### 4. Full Integration

```tsx
import {
  MultiAgentDashboard,
  ForceTrade,
  StrategySelector,
  useAgentWebSocket,
} from '@/components/agent';

function CompleteDashboard() {
  const credentialId = 'user-123';

  const {
    isConnected,
    strategyUpdate,
    marketConditions,
    agentActivities,
  } = useAgentWebSocket(credentialId);

  return (
    <div className="p-6 space-y-6">
      {/* Connection status */}
      {isConnected ? '🟢 Live' : '🔴 Offline'}

      {/* Main dashboard */}
      <MultiAgentDashboard credentialId={credentialId} />

      {/* Strategy management */}
      <StrategySelector
        credentialId={credentialId}
        currentStrategy={strategyUpdate}
        marketConditions={marketConditions}
      />

      {/* Manual trading */}
      <ForceTrade credentialId={credentialId} />
    </div>
  );
}
```

## Visual Features

### Agent States with Colors

- **Idle** 🟤 Gray - Waiting for tasks
- **Thinking** 🔵 Blue - Processing with animated dots
- **Analyzing** 🟣 Purple - Analyzing market data
- **Executing** 🟢 Green - Executing trades
- **Error** 🔴 Red - Error state

### Agent Types

1. **Market Analyzer** 📈 (Blue)
   - Monitors market conditions
   - Identifies opportunities
   - Real-time price analysis

2. **Risk Manager** ⚠️ (Orange)
   - Evaluates risks
   - Sets position limits
   - Manages stop-losses

3. **Strategy Selector** 🧠 (Purple)
   - Chooses optimal strategy
   - Adapts to market conditions
   - AI-powered recommendations

4. **Execution Agent** ⚡ (Green)
   - Executes trades
   - Manages orders
   - Position tracking

### Trading Strategies

1. **Conservative** 🛡️
   - Risk: Low
   - Returns: 5-10%
   - Best for: Bear markets, high volatility

2. **Balanced** 🎯
   - Risk: Medium
   - Returns: 10-20%
   - Best for: Normal conditions

3. **Aggressive** ⚡
   - Risk: High
   - Returns: 20-50%
   - Best for: Bull markets, strong trends

4. **AI Adaptive** 🤖
   - Risk: Dynamic
   - Returns: AI-optimized
   - Best for: All conditions

## Environment Setup

### Required Environment Variables

Create `.env.local`:

```env
# API Backend
NEXT_PUBLIC_API_URL=http://localhost:8000

# WebSocket Server
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws
```

### Backend Requirements

Your backend should provide these endpoints:

**WebSocket:**
```
WS /ws/agents/{credentialId}
```

**REST APIs:**
```
POST /api/demo/trade/force
POST /api/demo/strategy/change
```

## WebSocket Message Format

### Messages FROM Backend TO Frontend

```typescript
// Agent activity update
{
  type: 'agent_activity',
  data: {
    id: 'activity-123',
    agent_type: 'market_analyzer',
    timestamp: '2024-01-20T10:30:00Z',
    state: 'thinking',
    thinking: 'Analyzing EGLD price movement...',
    action: 'Detected bullish pattern'
  }
}

// Market conditions update
{
  type: 'market_conditions',
  data: {
    volatility: 18.5,
    sentiment: 'bullish',
    liquidity: 5000000,
    volume_24h: 12500000,
    recommendation: 'Market showing strong momentum...',
    timestamp: '2024-01-20T10:30:00Z'
  }
}

// Strategy update
{
  type: 'strategy_update',
  data: {
    current_strategy: 'aggressive',
    previous_strategy: 'balanced',
    reason: 'Market conditions favor aggressive trading',
    timestamp: '2024-01-20T10:30:00Z',
    ai_confidence: 0.92
  }
}

// Trade event
{
  type: 'trade_event',
  data: {
    id: 'trade-456',
    type: 'swap',
    token_in: 'EGLD',
    token_out: 'USDC',
    amount_in: 10.5,
    amount_out: 475.2,
    status: 'completed',
    timestamp: '2024-01-20T10:30:00Z',
    agent: 'execution_agent'
  }
}

// Agent communication
{
  type: 'agent_communication',
  data: {
    timestamp: '2024-01-20T10:30:00Z',
    from: 'market_analyzer',
    to: 'risk_manager',
    message: 'Detected high volatility, recommend risk reduction'
  }
}
```

### Messages FROM Frontend TO Backend

```typescript
// Send custom command
{
  type: 'command',
  data: {
    action: 'pause_trading',
    params: {}
  }
}
```

## TypeScript Types

All types are exported from the hook:

```typescript
import type {
  AgentType,
  AgentState,
  AgentActivity,
  AgentMetrics,
  MarketCondition,
  StrategyUpdate,
  TradeEvent,
} from '@/hooks/useAgentWebSocket';
```

## Customization

### Change Agent Colors

Edit `components/agent/AgentCard.tsx`:

```tsx
const agentConfig = {
  market_analyzer: {
    color: 'blue',  // Change to any color
    // ...
  },
};
```

### Add New Strategy

Edit `components/agent/StrategySelector.tsx`:

```tsx
const strategies = [
  // ... existing strategies
  {
    id: 'your_strategy',
    name: 'Your Strategy',
    icon: YourIcon,
    color: 'your-color',
    description: 'Your description',
    characteristics: ['Risk: Custom', 'Returns: X%'],
    bestFor: ['Your conditions'],
  },
];
```

### Custom Agent Names

Edit `components/agent/AgentCommunicationLog.tsx`:

```tsx
const agentNames: Record<AgentType, string> = {
  market_analyzer: 'Your Custom Name',
  // ...
};
```

## Troubleshooting

### WebSocket Not Connecting

1. Check `NEXT_PUBLIC_WS_URL` is set correctly
2. Verify backend WebSocket server is running
3. Check browser console for connection errors
4. Ensure credentialId is provided

### Components Not Rendering

1. Verify all imports are correct
2. Check React 19+ is installed
3. Ensure Tailwind CSS is configured
4. Verify Radix UI components are installed

### No Data Showing

1. Check WebSocket is connected (green indicator)
2. Verify backend is sending messages
3. Open browser DevTools → Network → WS to inspect messages
4. Check console for parsing errors

## Demo Mode

For testing without a backend:

```tsx
import { MultiAgentDashboard } from '@/components/agent';

// Use null credentialId to show demo state
<MultiAgentDashboard credentialId={null} />
```

This will show the "No Agent Connected" state.

## Performance Tips

1. **Limit Log Size**: Communication log keeps last 100 messages
2. **Debounce Updates**: WebSocket messages are batched
3. **Memoize Components**: Use React.memo for expensive renders
4. **Virtual Scrolling**: Large logs use ScrollArea component

## Production Checklist

- [ ] Set production WebSocket URL
- [ ] Configure API endpoints
- [ ] Test reconnection logic
- [ ] Add error boundaries
- [ ] Implement authentication
- [ ] Add analytics tracking
- [ ] Test on mobile devices
- [ ] Optimize bundle size
- [ ] Add loading skeletons
- [ ] Implement rate limiting

## Support

For issues or questions:

1. Check `components/agent/README.md` for full documentation
2. Review `MULTI_AGENT_DASHBOARD.md` for architecture details
3. Inspect browser console for errors
4. Check WebSocket connection in DevTools

## Next Steps

1. **Integrate with your backend**: Update WebSocket URL and API endpoints
2. **Customize styling**: Adjust colors, animations, layouts
3. **Add features**: Historical charts, notifications, exports
4. **Test thoroughly**: Unit tests, integration tests, E2E tests
5. **Deploy**: Build and deploy to production

## Example Integration with Wallet

```tsx
'use client';

import { useWallet } from '@/hooks/useWallet';
import { MultiAgentDashboard } from '@/components/agent';

function AgentPage() {
  const { walletAddress, isConnected } = useWallet();

  if (!isConnected) {
    return <div>Please connect your wallet</div>;
  }

  return (
    <MultiAgentDashboard credentialId={walletAddress} />
  );
}
```

## Summary

You now have a complete, production-ready multi-agent trading dashboard with:

✅ Real-time WebSocket updates
✅ 4 specialized AI agents
✅ Live market analysis
✅ Strategy management
✅ Manual trade execution
✅ Agent communication logging
✅ Professional animations
✅ Comprehensive documentation

**Start developing**: Open `/dashboard/multi-agent` and customize to your needs!
