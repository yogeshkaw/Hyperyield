# Multi-Agent Trading Dashboard Components

A comprehensive suite of React components for building real-time multi-agent trading dashboards with WebSocket integration.

## Features

- **Real-time Agent Monitoring**: Live status updates for all trading agents
- **Agent Communication Logging**: Track inter-agent communication and coordination
- **Market Conditions Dashboard**: Live market metrics and AI-powered recommendations
- **Strategy Selection UI**: Visual strategy switching with AI recommendations
- **Force Trade Interface**: Manual trade execution with safety warnings
- **Smooth Animations**: Professional animations for state changes and transitions
- **WebSocket Integration**: Automatic reconnection and error handling

## Components

### 1. MultiAgentDashboard

Main dashboard component that orchestrates all agent displays.

```tsx
import { MultiAgentDashboard } from '@/components/agent';

<MultiAgentDashboard credentialId={credentialId} />
```

**Props:**
- `credentialId`: User's credential ID for agent identification

**Features:**
- Connection status banner
- Grid of agent cards
- Market conditions panel
- Communication log

### 2. AgentCard

Individual agent display card with live status and thinking streams.

```tsx
import { AgentCard } from '@/components/agent';

<AgentCard
  agentType="market_analyzer"
  activity={activity}
  metrics={metrics}
  isConnected={isConnected}
/>
```

**Props:**
- `agentType`: 'market_analyzer' | 'risk_manager' | 'strategy_selector' | 'execution_agent'
- `activity`: Current agent activity data
- `metrics`: Performance metrics
- `isConnected`: WebSocket connection status

**Agent States:**
- `idle`: Gray - Agent waiting
- `thinking`: Blue - Agent reasoning
- `analyzing`: Purple - Analyzing data
- `executing`: Green - Executing action
- `error`: Red - Error state

**Visual Features:**
- Animated background gradients for active states
- Thinking bubble with latest reasoning
- Performance metrics grid
- Action history
- Success rate and execution time displays

### 3. ForceTrade

Manual trade execution button with confirmation modal.

```tsx
import { ForceTrade } from '@/components/agent';

<ForceTrade
  credentialId={credentialId}
  onTradeExecuted={(result) => console.log(result)}
/>
```

**Props:**
- `credentialId`: User's credential ID
- `onTradeExecuted`: Callback when trade completes

**Features:**
- Popular trading pair selection
- Amount input with validation
- Real-time trade estimation
- Price impact warnings
- Safety confirmation modal
- Loading states during execution

### 4. StrategySelector

Visual strategy selection and switching interface.

```tsx
import { StrategySelector } from '@/components/agent';

<StrategySelector
  credentialId={credentialId}
  currentStrategy={strategyUpdate}
  marketConditions={marketConditions}
  onStrategyChange={(strategy) => console.log(strategy)}
/>
```

**Props:**
- `credentialId`: User's credential ID
- `currentStrategy`: Current strategy data
- `marketConditions`: Live market conditions
- `onStrategyChange`: Callback when strategy changes

**Available Strategies:**
- **Conservative**: Low risk, steady returns (5-10%)
- **Balanced**: Moderate risk/reward (10-20%)
- **Aggressive**: High risk, high reward (20-50%)
- **AI Adaptive**: AI-driven dynamic strategy

**Features:**
- AI-powered strategy recommendations
- Market condition indicators
- Strategy history timeline
- Confidence scores
- Visual strategy cards with animations

### 5. MarketConditionsPanel

Live market metrics and AI analysis display.

```tsx
import { MarketConditionsPanel } from '@/components/agent';

<MarketConditionsPanel conditions={marketConditions} />
```

**Props:**
- `conditions`: Market condition data

**Displays:**
- Volatility level with color coding
- Market sentiment (bullish/bearish/neutral)
- Liquidity metrics
- 24h trading volume
- AI market analysis and recommendations

### 6. AgentCommunicationLog

Timeline of agent-to-agent communication.

```tsx
import { AgentCommunicationLog } from '@/components/agent';

<AgentCommunicationLog log={communicationLog} />
```

**Props:**
- `log`: Array of communication messages

**Features:**
- Scrollable timeline view
- Color-coded by agent type
- Timestamp display
- Expand/collapse for long logs
- Smooth animations for new messages

## WebSocket Hook

### useAgentWebSocket

Main hook for WebSocket communication with agents.

```tsx
import { useAgentWebSocket } from '@/hooks/useAgentWebSocket';

const {
  isConnected,
  connectionError,
  agentActivities,
  agentMetrics,
  marketConditions,
  strategyUpdate,
  tradeEvents,
  communicationLog,
  sendMessage,
  reconnect,
} = useAgentWebSocket(credentialId);
```

**Returns:**
- `isConnected`: Connection status
- `connectionError`: Error message if any
- `agentActivities`: Map of agent activities
- `agentMetrics`: Map of agent performance metrics
- `marketConditions`: Current market conditions
- `strategyUpdate`: Latest strategy update
- `tradeEvents`: Array of recent trades
- `communicationLog`: Agent communication history
- `sendMessage`: Function to send messages to backend
- `reconnect`: Function to manually reconnect

**Message Types:**
- `agent_activity`: Agent status updates
- `agent_metrics`: Performance metrics
- `market_conditions`: Market data updates
- `strategy_update`: Strategy changes
- `trade_event`: Trade execution events
- `agent_communication`: Inter-agent messages

**Auto-reconnection:**
- Exponential backoff (1s, 2s, 4s, 8s, 16s, 30s max)
- Maximum 5 reconnection attempts
- Automatic cleanup on unmount

## Styling

All components use Tailwind CSS with custom animations:

**Color Scheme:**
- Blue: Market Analyzer
- Orange: Risk Manager
- Purple: Strategy Selector
- Green: Execution Agent

**Animations:**
- `animate-pulse`: Pulsing indicators
- `animate-spin`: Loading spinners
- `animate-bounce`: Thinking dots
- `animate-in slide-in-from-top`: Slide in animations
- Custom gradient animations for active states

## API Integration

Components expect these API endpoints:

### Force Trade
```
POST /api/demo/trade/force
Body: { credential_id, token_in, token_out, amount_in }
```

### Strategy Change
```
POST /api/demo/strategy/change
Body: { credential_id, strategy }
```

### WebSocket Connection
```
WS /ws/agents/{credentialId}
```

## Environment Variables

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws
```

## Usage Example

Complete example integrating all components:

```tsx
'use client';

import React, { useState } from 'react';
import {
  MultiAgentDashboard,
  ForceTrade,
  StrategySelector,
  useAgentWebSocket,
} from '@/components/agent';

export default function TradingPage() {
  const [credentialId] = useState('user-123');

  const {
    strategyUpdate,
    marketConditions,
    isConnected,
  } = useAgentWebSocket(credentialId);

  return (
    <div className="space-y-6 p-6">
      <h1>Multi-Agent Trading Dashboard</h1>

      {/* Main agent dashboard */}
      <MultiAgentDashboard credentialId={credentialId} />

      {/* Strategy selector */}
      <StrategySelector
        credentialId={credentialId}
        currentStrategy={strategyUpdate}
        marketConditions={marketConditions}
        onStrategyChange={(strategy) => console.log('Changed to:', strategy)}
      />

      {/* Force trade button */}
      <ForceTrade
        credentialId={credentialId}
        onTradeExecuted={(result) => console.log('Trade result:', result)}
      />
    </div>
  );
}
```

## TypeScript Types

```typescript
type AgentType = 'market_analyzer' | 'risk_manager' | 'strategy_selector' | 'execution_agent';
type AgentState = 'idle' | 'thinking' | 'analyzing' | 'executing' | 'error';

interface AgentActivity {
  id: string;
  agent_type: AgentType;
  timestamp: string;
  state: AgentState;
  thinking?: string;
  action?: string;
  data?: any;
}

interface AgentMetrics {
  agent_type: AgentType;
  success_rate: number;
  avg_execution_time: number;
  total_actions: number;
  errors: number;
}

interface MarketCondition {
  volatility: number;
  sentiment: 'bullish' | 'bearish' | 'neutral';
  liquidity: number;
  volume_24h: number;
  recommendation: string;
  timestamp: string;
}

interface StrategyUpdate {
  current_strategy: string;
  previous_strategy?: string;
  reason: string;
  timestamp: string;
  ai_confidence: number;
}

interface TradeEvent {
  id: string;
  type: 'buy' | 'sell' | 'swap';
  token_in: string;
  token_out: string;
  amount_in: number;
  amount_out: number;
  status: 'pending' | 'executing' | 'completed' | 'failed';
  timestamp: string;
  agent: AgentType;
}
```

## Performance Considerations

- **Memoization**: Components use React.memo for expensive renders
- **Debouncing**: WebSocket messages are debounced to prevent UI thrashing
- **Virtual Scrolling**: Communication log uses react-window for large datasets
- **Lazy Loading**: Components support code splitting
- **Connection Pooling**: Single WebSocket connection shared across components

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Dependencies

- React 18+
- Next.js 15+
- Tailwind CSS 3+
- Radix UI components
- Lucide React icons
- class-variance-authority
- tailwind-merge

## License

MIT

## Author

HyperYield Team

## Contributing

Contributions welcome! Please read our contributing guidelines before submitting PRs.
