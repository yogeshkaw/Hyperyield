# Agent Visibility System Design

## Overview

The Agent Visibility System provides real-time transparency into what each agent is thinking, analyzing, and deciding. This document details the frontend components, state management, visualization techniques, and user experience design.

## Design Goals

1. **Transparency**: Users can see exactly what each agent is doing
2. **Real-time**: Updates appear instantly as agents work
3. **Non-intrusive**: Visibility doesn't slow down agent execution
4. **Intuitive**: Easy to understand agent thought processes
5. **Actionable**: Users can intervene or adjust based on visibility

## Frontend Architecture

### Component Hierarchy

```
AgentDashboard
├── AgentStatusOverview
│   ├── AgentCard (Market Analysis)
│   ├── AgentCard (Strategy)
│   ├── AgentCard (Risk Management)
│   └── AgentCard (Execution)
├── AgentThoughtStream
│   ├── ThoughtCard
│   ├── ThoughtCard
│   └── ThoughtCard
├── AgentDecisionHistory
│   ├── DecisionCard
│   ├── DecisionCard
│   └── DecisionCard
├── AgentCommunicationFlow
│   └── CommunicationDiagram
└── AgentPerformanceMetrics
    ├── MetricChart
    ├── MetricChart
    └── MetricChart
```

## Core Components

### 1. Agent Status Overview

Shows current state of all agents at a glance.

**Visual Design**:
```
┌──────────────────────────────────────────────────────────────┐
│                    Agent Status Overview                      │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │ Market      │  │ Strategy    │  │ Risk Mgmt   │         │
│  │ Analysis    │  │             │  │             │         │
│  │             │  │             │  │             │         │
│  │ ⚡ANALYZING │  │ ⏸ IDLE      │  │ ⏸ IDLE      │         │
│  │             │  │             │  │             │         │
│  │ Last: 2s ago│  │ Last: 5s ago│  │ Last: 5s ago│         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
│                                                               │
│  ┌─────────────┐                                             │
│  │ Execution   │                                             │
│  │             │                                             │
│  │ ⏸ IDLE      │                                             │
│  │             │                                             │
│  │ Last: 1m ago│                                             │
│  └─────────────┘                                             │
│                                                               │
└──────────────────────────────────────────────────────────────┘
```

**Component Implementation**:

```typescript
import React from 'react';
import { useAgentState } from './hooks/useAgentState';

interface AgentCardProps {
  agentId: string;
  agentName: string;
  state: AgentExecutionState;
  lastExecution: string;
  performanceMetrics?: {
    success_rate: number;
    avg_execution_time_ms: number;
  };
}

export function AgentCard({
  agentId,
  agentName,
  state,
  lastExecution,
  performanceMetrics
}: AgentCardProps) {
  const stateColors = {
    idle: 'bg-gray-500',
    thinking: 'bg-blue-500 animate-pulse',
    analyzing: 'bg-purple-500 animate-pulse',
    deciding: 'bg-yellow-500 animate-pulse',
    executing: 'bg-green-500 animate-pulse',
    error: 'bg-red-500'
  };

  const stateIcons = {
    idle: '⏸',
    thinking: '🤔',
    analyzing: '⚡',
    deciding: '🎯',
    executing: '▶️',
    error: '❌'
  };

  return (
    <div className={`agent-card p-4 rounded-lg border-2 ${stateColors[state]}`}>
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-lg font-bold">{agentName}</h3>
        <span className="text-2xl">{stateIcons[state]}</span>
      </div>

      <div className="state-indicator">
        <span className={`px-3 py-1 rounded-full text-sm font-medium ${stateColors[state]}`}>
          {state.toUpperCase()}
        </span>
      </div>

      <div className="text-sm text-gray-600 mt-2">
        Last execution: {formatRelativeTime(lastExecution)}
      </div>

      {performanceMetrics && (
        <div className="metrics mt-3 text-xs">
          <div>Success Rate: {(performanceMetrics.success_rate * 100).toFixed(1)}%</div>
          <div>Avg Time: {performanceMetrics.avg_execution_time_ms}ms</div>
        </div>
      )}
    </div>
  );
}

export function AgentStatusOverview() {
  const agents = useAgentState();

  return (
    <div className="agent-status-overview">
      <h2 className="text-2xl font-bold mb-4">Agent Status</h2>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {agents.map(agent => (
          <AgentCard
            key={agent.agent_id}
            agentId={agent.agent_id}
            agentName={agent.name}
            state={agent.state}
            lastExecution={agent.last_execution}
            performanceMetrics={agent.performance_metrics}
          />
        ))}
      </div>
    </div>
  );
}
```

### 2. Agent Thought Stream

Real-time stream of agent thoughts and observations.

**Visual Design**:
```
┌──────────────────────────────────────────────────────────────┐
│                    Agent Thought Stream                       │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  [14:30:45] 🤔 Market Analysis                               │
│  OBSERVATION: Fetching current market data from xExchange    │
│  Details: Monitoring 5 trading pairs                         │
│                                                               │
│  [14:30:46] ⚡ Market Analysis                               │
│  ANALYSIS: Detected high volatility in EGLD/USDC pair        │
│  Confidence: 92%                                              │
│  Data: volatility_index=32.5, current_price=$45.23           │
│                                                               │
│  [14:30:48] 🎯 Strategy                                      │
│  DECISION: Proposing DCA trade                               │
│  Rationale: DCA interval reached, price within range         │
│  Confidence: 87%                                              │
│                                                               │
│  [Auto-scroll: ON] [Filter: All] [Export]                   │
└──────────────────────────────────────────────────────────────┘
```

**Component Implementation**:

```typescript
import React, { useEffect, useRef } from 'react';
import { useWebSocket } from './hooks/useWebSocket';

interface ThoughtEvent {
  timestamp: string;
  agent_name: string;
  category: ThoughtCategory;
  content: string;
  confidence?: number;
  data?: Record<string, any>;
}

export function AgentThoughtStream() {
  const [thoughts, setThoughts] = React.useState<ThoughtEvent[]>([]);
  const [autoScroll, setAutoScroll] = React.useState(true);
  const [filter, setFilter] = React.useState<ThoughtCategory | 'all'>('all');
  const streamRef = useRef<HTMLDivElement>(null);

  const { isConnected } = useWebSocket({
    url: 'wss://api.hyperyield.io/ws',
    token: 'user-jwt-token',
    userId: 'user_123',
    onMessage: (event) => {
      if (event.type === 'agent_thought') {
        setThoughts(prev => [event, ...prev].slice(0, 100)); // Keep last 100
      }
    }
  });

  useEffect(() => {
    if (autoScroll && streamRef.current) {
      streamRef.current.scrollTop = 0;
    }
  }, [thoughts, autoScroll]);

  const filteredThoughts = filter === 'all'
    ? thoughts
    : thoughts.filter(t => t.thought.category === filter);

  const categoryIcons = {
    observation: '👁️',
    analysis: '⚡',
    reasoning: '🧠',
    decision: '🎯',
    planning: '📋',
    warning: '⚠️'
  };

  const categoryColors = {
    observation: 'bg-blue-100 text-blue-800',
    analysis: 'bg-purple-100 text-purple-800',
    reasoning: 'bg-yellow-100 text-yellow-800',
    decision: 'bg-green-100 text-green-800',
    planning: 'bg-indigo-100 text-indigo-800',
    warning: 'bg-red-100 text-red-800'
  };

  return (
    <div className="agent-thought-stream">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-2xl font-bold">Agent Thoughts</h2>
        <div className="controls flex gap-2">
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value as any)}
            className="px-3 py-1 border rounded"
          >
            <option value="all">All</option>
            <option value="observation">Observations</option>
            <option value="analysis">Analysis</option>
            <option value="reasoning">Reasoning</option>
            <option value="decision">Decisions</option>
            <option value="warning">Warnings</option>
          </select>
          <button
            onClick={() => setAutoScroll(!autoScroll)}
            className={`px-3 py-1 rounded ${autoScroll ? 'bg-blue-500 text-white' : 'bg-gray-200'}`}
          >
            Auto-scroll: {autoScroll ? 'ON' : 'OFF'}
          </button>
        </div>
      </div>

      <div
        ref={streamRef}
        className="thought-stream-container h-96 overflow-y-auto bg-gray-50 rounded-lg p-4 space-y-3"
      >
        {filteredThoughts.map((thought, index) => (
          <div
            key={index}
            className="thought-card bg-white p-3 rounded shadow-sm border-l-4 border-blue-500"
          >
            <div className="flex items-center gap-2 mb-2">
              <span className="text-xs text-gray-500">
                {formatTime(thought.timestamp)}
              </span>
              <span className="text-lg">{categoryIcons[thought.thought.category]}</span>
              <span className="font-semibold text-sm">{thought.agent.name}</span>
              <span className={`px-2 py-1 rounded text-xs ${categoryColors[thought.thought.category]}`}>
                {thought.thought.category.toUpperCase()}
              </span>
            </div>

            <div className="content text-sm">
              {thought.thought.content}
            </div>

            {thought.thought.confidence && (
              <div className="confidence mt-2">
                <div className="flex items-center gap-2">
                  <span className="text-xs text-gray-600">Confidence:</span>
                  <div className="flex-1 bg-gray-200 rounded-full h-2">
                    <div
                      className="bg-green-500 h-2 rounded-full"
                      style={{ width: `${thought.thought.confidence * 100}%` }}
                    />
                  </div>
                  <span className="text-xs font-medium">
                    {(thought.thought.confidence * 100).toFixed(0)}%
                  </span>
                </div>
              </div>
            )}

            {thought.thought.data && (
              <div className="data mt-2 text-xs text-gray-600">
                {Object.entries(thought.thought.data).map(([key, value]) => (
                  <div key={key}>
                    <span className="font-medium">{key}:</span> {JSON.stringify(value)}
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
```

### 3. Agent Decision History

Timeline of agent decisions with rationale.

**Visual Design**:
```
┌──────────────────────────────────────────────────────────────┐
│                   Agent Decision History                      │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  ○─────────────────────────────────────────────────○        │
│  │                                                   │        │
│  │ [14:30:48] Strategy Agent                        │        │
│  │ DECISION: Trade Proposed                         │        │
│  │ Action: Swap 100 USDC → 2.21 EGLD                │        │
│  │ Rationale: DCA interval reached, price OK        │        │
│  │ Confidence: 87%                                   │        │
│  │                                                   │        │
│  │ Alternatives Considered:                         │        │
│  │  • Wait for lower price (rejected: 43%)         │        │
│  │    Reason: DCA prioritizes consistency           │        │
│  │                                                   │        │
│  ○──────────────────────────────[View Details]──────○        │
│                                                               │
│  ○─────────────────────────────────────────────────○        │
│  │                                                   │        │
│  │ [14:30:50] Risk Management Agent                │        │
│  │ DECISION: Trade Approved                         │        │
│  │ Risk Score: 0.34 (Low)                           │        │
│  │ All checks passed ✓                              │        │
│  │                                                   │        │
│  ○──────────────────────────────[View Details]──────○        │
│                                                               │
└──────────────────────────────────────────────────────────────┘
```

**Component Implementation**:

```typescript
import React from 'react';

interface DecisionEvent {
  timestamp: string;
  agent_name: string;
  decision_type: string;
  action: string;
  rationale: string;
  confidence: number;
  alternatives_considered?: Array<{
    action: string;
    score: number;
    rejected_reason: string;
  }>;
  data: Record<string, any>;
}

export function AgentDecisionHistory() {
  const [decisions, setDecisions] = React.useState<DecisionEvent[]>([]);
  const [expandedDecision, setExpandedDecision] = React.useState<string | null>(null);

  const { isConnected } = useWebSocket({
    url: 'wss://api.hyperyield.io/ws',
    token: 'user-jwt-token',
    userId: 'user_123',
    onMessage: (event) => {
      if (event.type === 'agent_decision') {
        setDecisions(prev => [event, ...prev].slice(0, 50)); // Keep last 50
      }
    }
  });

  const decisionTypeIcons = {
    opportunity_identified: '🔍',
    trade_proposed: '📝',
    trade_approved: '✅',
    trade_rejected: '❌',
    strategy_switch: '🔄',
    risk_alert: '⚠️'
  };

  return (
    <div className="agent-decision-history">
      <h2 className="text-2xl font-bold mb-4">Decision History</h2>

      <div className="timeline space-y-4">
        {decisions.map((decision, index) => (
          <div key={index} className="decision-card">
            <div className="flex items-start gap-3">
              <div className="timeline-dot w-3 h-3 bg-blue-500 rounded-full mt-2" />
              <div className="flex-1 bg-white p-4 rounded-lg shadow border">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <span className="text-2xl">{decisionTypeIcons[decision.decision.decision_type]}</span>
                    <span className="font-semibold">{decision.agent.name}</span>
                    <span className="text-xs text-gray-500">
                      {formatTime(decision.timestamp)}
                    </span>
                  </div>
                  <span className={`px-2 py-1 rounded text-xs ${
                    decision.decision.decision_type.includes('approved') ? 'bg-green-100 text-green-800' :
                    decision.decision.decision_type.includes('rejected') ? 'bg-red-100 text-red-800' :
                    'bg-blue-100 text-blue-800'
                  }`}>
                    {decision.decision.decision_type.toUpperCase().replace('_', ' ')}
                  </span>
                </div>

                <div className="decision-content">
                  <div className="text-sm font-medium mb-1">
                    Action: {decision.decision.action}
                  </div>
                  <div className="text-sm text-gray-700 mb-2">
                    {decision.decision.rationale}
                  </div>

                  <div className="confidence-bar mb-3">
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-gray-600">Confidence:</span>
                      <div className="flex-1 bg-gray-200 rounded-full h-2">
                        <div
                          className="bg-green-500 h-2 rounded-full"
                          style={{ width: `${decision.decision.confidence * 100}%` }}
                        />
                      </div>
                      <span className="text-xs font-medium">
                        {(decision.decision.confidence * 100).toFixed(0)}%
                      </span>
                    </div>
                  </div>

                  {decision.decision.alternatives_considered && (
                    <div className="alternatives mt-3 p-2 bg-gray-50 rounded">
                      <div className="text-xs font-semibold mb-2">Alternatives Considered:</div>
                      {decision.decision.alternatives_considered.map((alt, idx) => (
                        <div key={idx} className="text-xs text-gray-700 mb-1">
                          • {alt.action} (score: {(alt.score * 100).toFixed(0)}%)
                          <br />
                          <span className="ml-4 text-gray-600">Reason: {alt.rejected_reason}</span>
                        </div>
                      ))}
                    </div>
                  )}

                  <button
                    onClick={() => setExpandedDecision(expandedDecision === decision.timestamp ? null : decision.timestamp)}
                    className="text-xs text-blue-600 hover:underline mt-2"
                  >
                    {expandedDecision === decision.timestamp ? 'Hide' : 'View'} Details
                  </button>

                  {expandedDecision === decision.timestamp && (
                    <div className="details mt-3 p-3 bg-gray-50 rounded text-xs">
                      <pre>{JSON.stringify(decision.decision.data, null, 2)}</pre>
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
```

### 4. Agent Communication Flow

Visualize communication between agents.

**Visual Design**:
```
┌──────────────────────────────────────────────────────────────┐
│                Agent Communication Flow                       │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│   Market Analysis ──────────────────→ Strategy               │
│        │                                  │                   │
│        │ "Market analysis complete"       │                   │
│        │ Found 3 opportunities            │                   │
│        │                                  │                   │
│        │                                  ▼                   │
│        │                      Strategy ──────→ Risk Mgmt      │
│        │                          │               │           │
│        │                          │ "Proposed     │           │
│        │                          │  DCA trade"   │           │
│        │                          │               ▼           │
│        │                          │    Risk Mgmt ──→ Execution│
│        │                          │       │          │        │
│        │                          │       │ "Trade   │        │
│        │                          │       │  approved"│        │
│        │                          │       │          ▼        │
│        │                          │       │    [Blockchain]   │
│        │                          │       │                   │
│                                                               │
└──────────────────────────────────────────────────────────────┘
```

## State Management

### React Context for Agent State

```typescript
import React, { createContext, useContext, useState, useEffect } from 'react';

interface AgentStateContextValue {
  agents: Record<string, AgentInfo>;
  thoughts: ThoughtEvent[];
  decisions: DecisionEvent[];
  communications: CommunicationEvent[];
  updateAgentState: (agentId: string, newState: AgentExecutionState) => void;
  addThought: (thought: ThoughtEvent) => void;
  addDecision: (decision: DecisionEvent) => void;
  addCommunication: (comm: CommunicationEvent) => void;
}

const AgentStateContext = createContext<AgentStateContextValue | null>(null);

export function AgentStateProvider({ children }: { children: React.ReactNode }) {
  const [agents, setAgents] = useState<Record<string, AgentInfo>>({});
  const [thoughts, setThoughts] = useState<ThoughtEvent[]>([]);
  const [decisions, setDecisions] = useState<DecisionEvent[]>([]);
  const [communications, setCommunications] = useState<CommunicationEvent[]>([]);

  // WebSocket integration
  const { isConnected } = useWebSocket({
    url: 'wss://api.hyperyield.io/ws',
    token: localStorage.getItem('auth_token') || '',
    userId: localStorage.getItem('user_id') || '',
    onMessage: (event) => {
      switch (event.type) {
        case 'agent_state_change':
          updateAgentState(event.agent.agent_id, event.agent.state.current);
          break;
        case 'agent_thought':
          addThought(event);
          break;
        case 'agent_decision':
          addDecision(event);
          break;
        case 'agent_communication':
          addCommunication(event);
          break;
      }
    }
  });

  const updateAgentState = (agentId: string, newState: AgentExecutionState) => {
    setAgents(prev => ({
      ...prev,
      [agentId]: {
        ...prev[agentId],
        state: newState,
        last_execution: new Date().toISOString()
      }
    }));
  };

  const addThought = (thought: ThoughtEvent) => {
    setThoughts(prev => [thought, ...prev].slice(0, 100));
  };

  const addDecision = (decision: DecisionEvent) => {
    setDecisions(prev => [decision, ...prev].slice(0, 50));
  };

  const addCommunication = (comm: CommunicationEvent) => {
    setCommunications(prev => [comm, ...prev].slice(0, 50));
  };

  return (
    <AgentStateContext.Provider
      value={{
        agents,
        thoughts,
        decisions,
        communications,
        updateAgentState,
        addThought,
        addDecision,
        addCommunication
      }}
    >
      {children}
    </AgentStateContext.Provider>
  );
}

export function useAgentState() {
  const context = useContext(AgentStateContext);
  if (!context) {
    throw new Error('useAgentState must be used within AgentStateProvider');
  }
  return context;
}
```

## Performance Optimizations

1. **Virtualized Lists**: Use react-window for long thought/decision lists
2. **Debounced Updates**: Batch rapid state updates
3. **Memoization**: Memo expensive rendering operations
4. **Lazy Loading**: Load historical data on demand
5. **WebSocket Compression**: Enable compression for large payloads

## Accessibility

1. **Screen Reader Support**: ARIA labels for all interactive elements
2. **Keyboard Navigation**: Full keyboard support
3. **Color Contrast**: WCAG AA compliant colors
4. **Focus Indicators**: Clear focus states
5. **Alternative Text**: Descriptive text for icons/graphics

## Testing

```typescript
import { render, screen, waitFor } from '@testing-library/react';
import { AgentThoughtStream } from './AgentThoughtStream';

describe('AgentThoughtStream', () => {
  it('renders thought stream', () => {
    render(<AgentThoughtStream />);
    expect(screen.getByText('Agent Thoughts')).toBeInTheDocument();
  });

  it('displays new thoughts', async () => {
    const { rerender } = render(<AgentThoughtStream />);

    // Simulate WebSocket event
    mockWebSocketEvent({
      type: 'agent_thought',
      agent: { name: 'market_analysis' },
      thought: {
        category: 'observation',
        content: 'Fetching market data'
      }
    });

    await waitFor(() => {
      expect(screen.getByText('Fetching market data')).toBeInTheDocument();
    });
  });
});
```

## Future Enhancements

1. **Agent Interaction Graph**: Visualize agent dependencies
2. **Replay Mode**: Replay past agent executions
3. **Agent Comparison**: Compare different agent runs
4. **Export to Timeline**: Export decisions as timeline
5. **Agent Health Dashboard**: Monitor agent performance
6. **Custom Filters**: User-defined thought/decision filters
7. **Notifications**: Alert on specific agent events
8. **Agent Debugging**: Step-through agent execution
