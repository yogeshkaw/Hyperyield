# Multi-Agent Trading System Architecture Overview

## Executive Summary

This document describes the comprehensive architecture for a multi-agent trading system with real-time visibility, dynamic strategy switching, and manual trade execution capabilities. The system provides transparency into agent decision-making processes while maintaining autonomous trading capabilities.

## System Architecture

### High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         User Interface Layer                              │
│  ┌────────────────┐  ┌──────────────────┐  ┌─────────────────────────┐ │
│  │  Dashboard UI  │  │  Agent Monitor   │  │  Force Trade Panel      │ │
│  │  (React)       │  │  (Real-time)     │  │  (Manual Execution)     │ │
│  └────────┬───────┘  └────────┬─────────┘  └─────────┬───────────────┘ │
└───────────┼──────────────────┼───────────────────────┼──────────────────┘
            │                  │                       │
┌───────────▼──────────────────▼───────────────────────▼──────────────────┐
│                      WebSocket Gateway Layer                              │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │         Event Broadcasting & State Synchronization                │  │
│  │  - Agent state updates   - Strategy changes   - Trade events      │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└───────────┬───────────────────────────────────────────────────────────┘
            │
┌───────────▼───────────────────────────────────────────────────────────┐
│                      FastAPI Backend Layer                              │
│  ┌────────────────┐  ┌──────────────────┐  ┌─────────────────────┐  │
│  │  REST APIs     │  │  WebSocket       │  │  Event Manager      │  │
│  │  Endpoints     │  │  Handlers        │  │  (pub/sub)          │  │
│  └────────┬───────┘  └────────┬─────────┘  └─────────┬───────────┘  │
└───────────┼──────────────────┼───────────────────────┼──────────────┘
            │                  │                       │
┌───────────▼──────────────────▼───────────────────────▼──────────────┐
│                  Agent Orchestration Layer (LangGraph)                │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    State Machine                              │  │
│  │  ┌────────────┐  ┌────────────┐  ┌──────────┐  ┌──────────┐ │  │
│  │  │   Market   │→ │  Strategy  │→ │   Risk   │→ │Execution │ │  │
│  │  │  Analysis  │  │  Selector  │  │   Mgmt   │  │  Agent   │ │  │
│  │  └────────────┘  └────────────┘  └──────────┘  └──────────┘ │  │
│  │                                                                │  │
│  │  ┌──────────────────────────────────────────────────────┐   │  │
│  │  │           Agent State Manager                         │   │  │
│  │  │  - Tracks agent thinking process                      │   │  │
│  │  │  - Publishes state changes to event bus               │   │  │
│  │  │  - Maintains agent decision history                   │   │  │
│  │  └──────────────────────────────────────────────────────┘   │  │
│  └──────────────────────────────────────────────────────────────┘  │
└───────────┬───────────────────────────────────────────────────────┘
            │
┌───────────▼───────────────────────────────────────────────────────────┐
│                      Data & Integration Layer                           │
│  ┌────────────────┐  ┌──────────────────┐  ┌─────────────────────┐  │
│  │  PostgreSQL    │  │  Redis Cache     │  │  MultiversX APIs    │  │
│  │  (Persistent)  │  │  (Real-time)     │  │  (Blockchain)       │  │
│  └────────────────┘  └──────────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Agent System with Visibility

Each agent in the system is instrumented with state tracking and event emission capabilities:

**Agent Wrapper Architecture**:
```python
class ObservableAgent(BaseAgent):
    """Base class for agents with real-time state visibility"""

    def __init__(self, name: str):
        self.name = name
        self.state = AgentExecutionState.IDLE
        self.current_thought = ""
        self.decision_history = []

    async def execute(self, state: AgentState) -> AgentState:
        # Emit state change: THINKING
        await self.emit_state_change(AgentExecutionState.THINKING)

        # Execute agent logic with thought tracking
        result = await self._execute_with_tracking(state)

        # Emit state change: COMPLETED
        await self.emit_state_change(AgentExecutionState.COMPLETED)

        return result
```

**Agent States**:
- `IDLE`: Waiting for work
- `THINKING`: Processing input and analyzing
- `ANALYZING`: Deep analysis in progress
- `DECIDING`: Making decision based on analysis
- `EXECUTING`: Performing action
- `WAITING_CONFIRMATION`: Waiting for external validation
- `COMPLETED`: Task finished
- `ERROR`: Error occurred

### 2. Strategy Switching System

**Dynamic Strategy Selector**:
The system continuously evaluates market conditions and switches strategies automatically based on:

1. **Market Condition Triggers**:
   - Volatility Index
   - Liquidity Levels
   - Trend Strength
   - Market Sentiment

2. **Performance Metrics**:
   - Win Rate
   - Sharpe Ratio
   - Drawdown
   - Profit Factor

3. **Risk Parameters**:
   - Portfolio Exposure
   - Correlation Risk
   - Liquidity Risk

4. **User Constraints**:
   - Allowed Trading Methods
   - Risk Tolerance
   - Time Preferences

**Strategy Switching Architecture**:
```
┌────────────────────────────────────────────────────────────┐
│              Strategy Switching Decision Engine             │
│                                                             │
│  ┌───────────────────────────────────────────────────┐    │
│  │        Market Condition Analyzer                   │    │
│  │  ┌─────────────┐  ┌────────────┐  ┌────────────┐ │    │
│  │  │ Volatility  │  │ Liquidity  │  │   Trend    │ │    │
│  │  │  Monitor    │  │  Monitor   │  │  Detector  │ │    │
│  │  └──────┬──────┘  └──────┬─────┘  └──────┬─────┘ │    │
│  └─────────┼────────────────┼───────────────┼───────┘    │
│            │                │               │             │
│  ┌─────────▼────────────────▼───────────────▼───────┐    │
│  │          Strategy Performance Evaluator           │    │
│  │  - Compare current strategy performance           │    │
│  │  - Evaluate alternative strategies                │    │
│  │  - Calculate confidence scores                    │    │
│  └─────────┬─────────────────────────────────────────┘    │
│            │                                              │
│  ┌─────────▼─────────────────────────────────────────┐    │
│  │          Decision Tree Processor                   │    │
│  │  ┌──────────────────────────────────────────┐     │    │
│  │  │ IF volatility > 30% AND liquidity > $1M  │     │    │
│  │  │ THEN recommend: Grid Trading (conf: 0.85)│     │    │
│  │  └──────────────────────────────────────────┘     │    │
│  └─────────┬─────────────────────────────────────────┘    │
│            │                                              │
│  ┌─────────▼─────────────────────────────────────────┐    │
│  │    Strategy Switch Executor                        │    │
│  │  - Validate switch conditions                      │    │
│  │  - Close current positions (if needed)             │    │
│  │  - Initialize new strategy                         │    │
│  │  - Emit strategy change event                      │    │
│  └────────────────────────────────────────────────────┘    │
└────────────────────────────────────────────────────────────┘
```

### 3. Force Trade System

Manual trade execution with safety checks:

**Force Trade Workflow**:
```
User Action → Validation → Confirmation → Injection → Execution
     │            │              │            │           │
     │            │              │            │           │
     ▼            ▼              ▼            ▼           ▼
┌────────┐  ┌─────────┐  ┌──────────┐  ┌─────────┐  ┌─────────┐
│ Trade  │  │ Check   │  │ User     │  │ Inject  │  │ Execute │
│ Input  │→ │ Limits  │→ │ Confirms │→ │ into    │→ │ Trade   │
│ Form   │  │ & Perms │  │ Details  │  │ Workflow│  │ via     │
│        │  │         │  │          │  │ State   │  │ Agent   │
└────────┘  └─────────┘  └──────────┘  └─────────┘  └─────────┘
                │
                │ (Rejection)
                ▼
           ┌─────────┐
           │ Error   │
           │ Message │
           └─────────┘
```

### 4. Real-Time Communication Layer

**WebSocket Event Architecture**:

```
┌──────────────────────────────────────────────────────────────┐
│                    WebSocket Manager                          │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              Connection Pool                            │ │
│  │  {user_id: [websocket_conn1, websocket_conn2, ...]}   │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                               │
│  ┌────────────────────────────────────────────────────────┐ │
│  │            Event Broadcasting Engine                    │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐ │ │
│  │  │ Agent Events │  │ Trade Events │  │ Strategy    │ │ │
│  │  │ Publisher    │  │ Publisher    │  │ Events Pub  │ │ │
│  │  └──────┬───────┘  └──────┬───────┘  └──────┬──────┘ │ │
│  └─────────┼──────────────────┼──────────────────┼────────┘ │
│            │                  │                  │          │
│  ┌─────────▼──────────────────▼──────────────────▼────────┐ │
│  │              Message Serialization                      │ │
│  │  - JSON encoding   - Compression   - Routing            │ │
│  └─────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
```

## Data Flow Diagrams

### Normal Trading Flow

```
Market Data → Market Analysis Agent → Strategy Agent → Risk Agent → Execution
     │              │                      │              │            │
     │              │                      │              │            │
     ▼              ▼                      ▼              ▼            ▼
  [Redis]      [Analysis                [Proposed    [Approved    [Executed
  Cache]        Result]                  Trades]      Trades]      Trades]
     │              │                      │              │            │
     └──────────────┴──────────────────────┴──────────────┴────────────┘
                                    │
                          ┌─────────▼─────────┐
                          │   Event Bus       │
                          │   (Publish)       │
                          └─────────┬─────────┘
                                    │
                          ┌─────────▼─────────┐
                          │  WebSocket        │
                          │  Broadcasting     │
                          └─────────┬─────────┘
                                    │
                          ┌─────────▼─────────┐
                          │  Frontend         │
                          │  Dashboard        │
                          └───────────────────┘
```

### Force Trade Flow

```
User Input → Validation → Confirmation → State Injection → Agent Execution
    │            │             │               │                 │
    │            │             │               │                 │
    ▼            ▼             ▼               ▼                 ▼
┌────────┐  ┌─────────┐  ┌──────────┐  ┌────────────┐  ┌──────────────┐
│ Force  │  │ Check:  │  │ WebSocket│  │ Create     │  │ Risk Agent   │
│ Trade  │→ │- Perms  │→ │ Dialog   │→ │ Synthetic  │→ │ validates &  │
│ API    │  │- Limits │  │ Confirm  │  │ Approved   │  │ passes to    │
│        │  │- Balance│  │          │  │ Trade      │  │ Execution    │
└────────┘  └─────────┘  └──────────┘  └────────────┘  └──────────────┘
                │                                              │
                │ (Fail)                                       │
                ▼                                              ▼
          ┌──────────┐                                  ┌──────────┐
          │ Reject & │                                  │ Execute  │
          │ Notify   │                                  │ on Chain │
          └──────────┘                                  └──────────┘
```

### Strategy Switching Flow

```
Continuous Monitoring → Evaluation → Decision → Switch → Notification
         │                  │           │         │           │
         │                  │           │         │           │
         ▼                  ▼           ▼         ▼           ▼
┌────────────────┐  ┌──────────┐  ┌────────┐  ┌────────┐  ┌────────┐
│ Market Monitor │  │ Compare  │  │ Check  │  │ Close  │  │ Emit   │
│ - Volatility   │→ │ Strategy │→ │ Switch │→ │ Current│→ │ Event  │
│ - Liquidity    │  │ Scores   │  │ Rules  │  │ Trades │  │ to     │
│ - Sentiment    │  │          │  │        │  │        │  │ WebSock│
└────────────────┘  └──────────┘  └────────┘  └────────┘  └────────┘
         │                                                      │
         │                                                      │
         └──────────────────┬───────────────────────────────────┘
                            │
                   ┌────────▼────────┐
                   │ Update Agent    │
                   │ State with      │
                   │ New Strategy    │
                   └─────────────────┘
```

## Key Design Patterns

### 1. Observable Pattern
Every agent implements observable interface to emit state changes and thoughts.

### 2. Strategy Pattern
Strategies are pluggable and can be swapped at runtime without stopping the system.

### 3. Event-Driven Architecture
All components communicate through events, enabling loose coupling and scalability.

### 4. State Machine Pattern
Agents and workflows follow well-defined state transitions.

### 5. Command Pattern
Force trades are implemented as commands that can be validated, queued, and executed.

## Non-Functional Requirements

### Performance
- Agent state updates: < 50ms latency
- WebSocket message delivery: < 100ms
- Strategy switch execution: < 500ms
- Force trade validation: < 200ms

### Scalability
- Support 1000+ concurrent WebSocket connections
- Handle 100+ agent state updates per second
- Process 10+ strategies in parallel evaluation

### Reliability
- 99.9% uptime for agent system
- Automatic reconnection for WebSocket clients
- Graceful degradation when LLM service is slow

### Security
- Validate all force trades against user permissions
- Rate limit force trade requests
- Audit log all manual interventions
- Encrypt WebSocket communications

## Technology Stack

### Backend
- FastAPI (REST APIs & WebSocket)
- LangGraph (Agent orchestration)
- SQLAlchemy (Database ORM)
- Redis (Real-time state & caching)
- Pydantic (Data validation)

### Frontend
- React 18+ (UI framework)
- WebSocket API (Real-time updates)
- Zustand or Redux (State management)
- Recharts (Visualization)
- TailwindCSS (Styling)

### Infrastructure
- PostgreSQL (Persistent storage)
- Redis (Cache & pub/sub)
- Docker (Containerization)
- Nginx (Reverse proxy)

## Deployment Architecture

```
                    ┌────────────────┐
                    │   Load         │
                    │   Balancer     │
                    └────────┬───────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
         ┌────▼────┐    ┌────▼────┐   ┌────▼────┐
         │ FastAPI │    │ FastAPI │   │ FastAPI │
         │ Instance│    │ Instance│   │ Instance│
         │   #1    │    │   #2    │   │   #3    │
         └────┬────┘    └────┬────┘   └────┬────┘
              │              │              │
              └──────────────┼──────────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
         ┌────▼────┐    ┌────▼────┐   ┌────▼────┐
         │ Redis   │    │PostgreSQL│   │ MultiversX│
         │ Cluster │    │ Primary  │   │   API     │
         └─────────┘    └──────────┘   └───────────┘
```

## Monitoring & Observability

### Metrics to Track
1. **Agent Performance**:
   - Execution time per agent
   - Success/failure rates
   - Decision quality scores

2. **WebSocket Health**:
   - Active connections
   - Message throughput
   - Latency percentiles

3. **Strategy Performance**:
   - Win rate per strategy
   - Average profit per trade
   - Strategy switch frequency

4. **System Health**:
   - API response times
   - Database query performance
   - Cache hit rates

### Logging Strategy
- Structured logging (JSON format)
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Distributed tracing with correlation IDs
- Centralized log aggregation

## Next Steps

1. Review and approve architecture
2. Implement agent communication protocol (see: 04-agent-communication-protocol.md)
3. Design WebSocket event schema (see: 05-websocket-event-schema.md)
4. Create strategy switching decision tree (see: 06-strategy-switching-design.md)
5. Implement force trade workflow (see: 07-force-trade-workflow.md)
6. Set up development environment
7. Begin implementation in sprints

## References

- LangGraph Documentation: https://langchain-ai.github.io/langgraph/
- FastAPI WebSocket Guide: https://fastapi.tiangolo.com/advanced/websockets/
- React WebSocket Best Practices: https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API
