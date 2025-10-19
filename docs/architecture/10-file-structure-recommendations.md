# File Structure Recommendations

## Overview

This document provides comprehensive file structure recommendations for the HyperYield multi-agent trading system, organized for scalability, maintainability, and clear separation of concerns.

## Complete Project Structure

```
hyperyield/
├── backend/
│   ├── src/
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── base.py                      # Observable base agent class
│   │   │   ├── state.py                     # AgentState TypedDict
│   │   │   ├── market_analysis.py           # Market analysis agent
│   │   │   ├── strategy.py                  # Strategy execution agent
│   │   │   ├── strategy_selector.py         # Strategy switching logic
│   │   │   ├── risk_management.py           # Risk validation agent
│   │   │   ├── execution.py                 # Blockchain execution agent
│   │   │   └── workflow.py                  # LangGraph workflow definition
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── agents.py                    # Agent status/control endpoints
│   │   │   ├── websocket.py                 # WebSocket endpoints
│   │   │   ├── force_trade.py               # Force trade endpoints
│   │   │   ├── portfolio.py                 # Portfolio endpoints
│   │   │   ├── strategy.py                  # Strategy management endpoints
│   │   │   └── health.py                    # Health check endpoints
│   │   │
│   │   ├── communication/
│   │   │   ├── __init__.py
│   │   │   ├── event_bus.py                 # Central event bus
│   │   │   ├── websocket_manager.py         # WebSocket connection manager
│   │   │   └── events.py                    # Event schemas/types
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── xexchange_service.py         # xExchange API integration
│   │   │   ├── jewelswap_service.py         # JewelSwap API integration
│   │   │   ├── autoscale_service.py         # Autoscale API integration
│   │   │   ├── multiversx.py                # MultiversX blockchain service
│   │   │   ├── market_monitor.py            # Market data aggregation
│   │   │   ├── multi_dex_router.py          # Cross-DEX routing
│   │   │   ├── portfolio_service.py         # Portfolio management
│   │   │   ├── agent_service.py             # Agent management service
│   │   │   └── force_trade_service.py       # Force trade validation/execution
│   │   │
│   │   ├── strategy/
│   │   │   ├── __init__.py
│   │   │   ├── evaluator.py                 # Strategy evaluation logic
│   │   │   ├── profiles.py                  # Strategy profile definitions
│   │   │   ├── switcher.py                  # Strategy switching coordinator
│   │   │   └── decision_tree.py             # Decision tree implementation
│   │   │
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py                      # User model
│   │   │   ├── permission.py                # Permission model
│   │   │   ├── trade.py                     # Trade model
│   │   │   ├── portfolio.py                 # Portfolio model
│   │   │   ├── agent_execution.py           # Agent execution log model
│   │   │   └── strategy_switch.py           # Strategy switch history model
│   │   │
│   │   ├── validation/
│   │   │   ├── __init__.py
│   │   │   ├── trade_validation.py          # Trade validation logic
│   │   │   ├── permission_validation.py     # Permission checks
│   │   │   └── force_trade_validation.py    # Force trade specific validation
│   │   │
│   │   ├── utils/
│   │   │   ├── __init__.py
│   │   │   ├── logger.py                    # Structured logging setup
│   │   │   ├── metrics.py                   # Performance metrics
│   │   │   ├── cache.py                     # Redis cache wrapper
│   │   │   └── helpers.py                   # Common helper functions
│   │   │
│   │   ├── config/
│   │   │   ├── __init__.py
│   │   │   ├── settings.py                  # Application settings
│   │   │   ├── database.py                  # Database configuration
│   │   │   └── redis.py                     # Redis configuration
│   │   │
│   │   └── main.py                          # FastAPI application entry point
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py                      # Pytest fixtures
│   │   ├── test_agents/
│   │   │   ├── test_market_analysis.py
│   │   │   ├── test_strategy.py
│   │   │   ├── test_risk_management.py
│   │   │   ├── test_execution.py
│   │   │   └── test_workflow.py
│   │   ├── test_api/
│   │   │   ├── test_agents_api.py
│   │   │   ├── test_websocket.py
│   │   │   ├── test_force_trade_api.py
│   │   │   └── test_portfolio_api.py
│   │   ├── test_services/
│   │   │   ├── test_xexchange_service.py
│   │   │   ├── test_portfolio_service.py
│   │   │   └── test_force_trade_service.py
│   │   ├── test_strategy/
│   │   │   ├── test_evaluator.py
│   │   │   ├── test_switcher.py
│   │   │   └── test_decision_tree.py
│   │   └── test_communication/
│   │       ├── test_event_bus.py
│   │       └── test_websocket_manager.py
│   │
│   ├── alembic/                             # Database migrations
│   │   ├── versions/
│   │   ├── env.py
│   │   └── script.py.mako
│   │
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── pyproject.toml
│   └── README.md
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── dashboard/
│   │   │   │   ├── page.tsx                 # Dashboard main page
│   │   │   │   ├── agents/
│   │   │   │   │   └── page.tsx             # Agent dashboard page
│   │   │   │   ├── portfolio/
│   │   │   │   │   └── page.tsx             # Portfolio page
│   │   │   │   ├── trades/
│   │   │   │   │   └── page.tsx             # Trade history page
│   │   │   │   └── strategy/
│   │   │   │       └── page.tsx             # Strategy configuration page
│   │   │   │
│   │   │   ├── layout.tsx
│   │   │   └── page.tsx
│   │   │
│   │   ├── components/
│   │   │   ├── agent/
│   │   │   │   ├── AgentStatusOverview.tsx  # Agent status cards
│   │   │   │   ├── AgentCard.tsx            # Individual agent card
│   │   │   │   ├── AgentThoughtStream.tsx   # Thought stream component
│   │   │   │   ├── AgentDecisionHistory.tsx # Decision timeline
│   │   │   │   ├── AgentCommunicationFlow.tsx # Agent communication viz
│   │   │   │   └── AgentPerformanceMetrics.tsx # Performance charts
│   │   │   │
│   │   │   ├── force-trade/
│   │   │   │   ├── ForceTradePa nel.tsx      # Force trade form
│   │   │   │   ├── ForceTradeConfirmation.tsx # Confirmation dialog
│   │   │   │   └── ForceTradeHistory.tsx    # Force trade history
│   │   │   │
│   │   │   ├── strategy/
│   │   │   │   ├── StrategySelector.tsx     # Strategy selection
│   │   │   │   ├── StrategyCard.tsx         # Strategy display card
│   │   │   │   ├── StrategySwitch.tsx       # Strategy switch notification
│   │   │   │   └── StrategyPerformance.tsx  # Strategy performance chart
│   │   │   │
│   │   │   ├── portfolio/
│   │   │   │   ├── PortfolioSummary.tsx     # Portfolio overview
│   │   │   │   ├── AssetAllocation.tsx      # Allocation chart
│   │   │   │   └── PositionsList.tsx        # Positions table
│   │   │   │
│   │   │   ├── trade/
│   │   │   │   ├── TradeHistory.tsx         # Trade history table
│   │   │   │   ├── TradeCard.tsx            # Individual trade card
│   │   │   │   └── TradeDetails.tsx         # Trade details modal
│   │   │   │
│   │   │   └── common/
│   │   │       ├── Header.tsx
│   │   │       ├── Sidebar.tsx
│   │   │       ├── Notification.tsx
│   │   │       └── Loading.tsx
│   │   │
│   │   ├── hooks/
│   │   │   ├── useWebSocket.ts              # WebSocket hook
│   │   │   ├── useAgentState.ts             # Agent state management hook
│   │   │   ├── usePortfolio.ts              # Portfolio data hook
│   │   │   ├── useStrategy.ts               # Strategy data hook
│   │   │   └── useForceTrade.ts             # Force trade hook
│   │   │
│   │   ├── contexts/
│   │   │   ├── AgentStateContext.tsx        # Agent state context
│   │   │   ├── WebSocketContext.tsx         # WebSocket context
│   │   │   └── AuthContext.tsx              # Authentication context
│   │   │
│   │   ├── services/
│   │   │   ├── api.ts                       # API client
│   │   │   ├── websocket.ts                 # WebSocket client
│   │   │   └── auth.ts                      # Authentication service
│   │   │
│   │   ├── types/
│   │   │   ├── agent.ts                     # Agent type definitions
│   │   │   ├── trade.ts                     # Trade type definitions
│   │   │   ├── portfolio.ts                 # Portfolio type definitions
│   │   │   ├── strategy.ts                  # Strategy type definitions
│   │   │   └── websocket.ts                 # WebSocket event types
│   │   │
│   │   ├── utils/
│   │   │   ├── format.ts                    # Formatting utilities
│   │   │   ├── validation.ts                # Validation utilities
│   │   │   └── constants.ts                 # Constants
│   │   │
│   │   └── styles/
│   │       ├── globals.css
│   │       └── tailwind.css
│   │
│   ├── public/
│   │   ├── images/
│   │   └── icons/
│   │
│   ├── tests/
│   │   ├── components/
│   │   ├── hooks/
│   │   └── utils/
│   │
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.js
│   ├── tailwind.config.js
│   └── README.md
│
├── docs/
│   ├── architecture/
│   │   ├── 01-system-overview.md
│   │   ├── 02-multi-agent-architecture.md
│   │   ├── 03-system-architecture-overview.md
│   │   ├── 04-agent-communication-protocol.md
│   │   ├── 05-websocket-event-schema.md
│   │   ├── 06-strategy-switching-design.md
│   │   ├── 07-force-trade-workflow.md
│   │   ├── 08-agent-visibility-system.md
│   │   ├── 09-data-flow-diagrams.md
│   │   └── 10-file-structure-recommendations.md (this file)
│   │
│   ├── specifications/
│   │   ├── 01-requirements.md
│   │   ├── 02-api-specification.md
│   │   ├── 03-websocket-specification.md
│   │   └── 04-database-schema.md
│   │
│   ├── integration/
│   │   ├── AZURE_OPENAI_IMPLEMENTATION.md
│   │   ├── MULTIVERSX_INTEGRATION.md
│   │   └── DEX_INTEGRATION.md
│   │
│   ├── guides/
│   │   ├── DEVELOPMENT_SETUP.md
│   │   ├── DEPLOYMENT.md
│   │   ├── TESTING.md
│   │   └── TROUBLESHOOTING.md
│   │
│   └── api/
│       ├── openapi.yaml
│       └── postman_collection.json
│
├── scripts/
│   ├── setup_dev.sh                         # Development environment setup
│   ├── run_tests.sh                         # Run all tests
│   ├── deploy.sh                            # Deployment script
│   ├── generate_docs.sh                     # Generate API documentation
│   └── seed_db.py                           # Database seeding script
│
├── docker/
│   ├── Dockerfile.backend                   # Backend Docker image
│   ├── Dockerfile.frontend                  # Frontend Docker image
│   ├── docker-compose.yml                   # Local development setup
│   └── docker-compose.prod.yml              # Production setup
│
├── .github/
│   ├── workflows/
│   │   ├── backend-tests.yml                # Backend CI/CD
│   │   ├── frontend-tests.yml               # Frontend CI/CD
│   │   └── deploy.yml                       # Deployment workflow
│   │
│   └── ISSUE_TEMPLATE/
│       ├── bug_report.md
│       └── feature_request.md
│
├── .gitignore
├── .env.example
├── README.md
└── LICENSE
```

## Key Backend Files Detail

### 1. Agent Communication (`backend/src/communication/event_bus.py`)

```python
"""
Central event bus for agent-to-agent and agent-to-client communication.
Handles event publishing, subscription, and broadcasting.
"""

from typing import Dict, Any, Callable, List
import asyncio
from datetime import datetime
import structlog

class EventBus:
    def __init__(self):
        self.subscribers: Dict[str, List[Callable]] = {}
        self.event_history: List[Dict] = []

    async def publish(self, event_type: str, event_data: Dict[str, Any], user_id: str):
        """Publish event to all subscribers"""
        pass

    def subscribe(self, event_type: str, callback: Callable):
        """Subscribe to specific event type"""
        pass

event_bus = EventBus()
```

### 2. WebSocket Manager (`backend/src/communication/websocket_manager.py`)

```python
"""
Manage WebSocket connections and broadcast events to clients.
"""

from fastapi import WebSocket
from typing import Dict, Set
import asyncio

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: str):
        """Accept new WebSocket connection"""
        pass

    def disconnect(self, websocket: WebSocket, user_id: str):
        """Remove WebSocket connection"""
        pass

    async def broadcast_to_user(self, user_id: str, message: dict):
        """Broadcast message to all user's connections"""
        pass

manager = ConnectionManager()
```

### 3. Force Trade Service (`backend/src/services/force_trade_service.py`)

```python
"""
Service for handling force trade validation and execution.
"""

from typing import Dict, Any
from src.validation.force_trade_validation import validate_force_trade
from src.agents.workflow import execute_agent_workflow

async def execute_force_trade(
    user_id: str,
    trade_input: Dict[str, Any]
) -> Dict[str, Any]:
    """Execute force trade with validation"""
    pass

async def confirm_force_trade(
    confirmation_id: str,
    confirmed: bool
) -> Dict[str, Any]:
    """Handle force trade confirmation"""
    pass
```

### 4. Strategy Evaluator (`backend/src/strategy/evaluator.py`)

```python
"""
Strategy evaluation and switching logic.
"""

from typing import Dict, Any
from src.strategy.profiles import StrategyProfile
from src.strategy.decision_tree import evaluate_strategy_switch

class StrategyEvaluator:
    def __init__(self):
        self.last_switch_time = None
        self.current_strategy = None

    async def evaluate(
        self,
        market_conditions: Dict[str, Any],
        current_strategy: str,
        user_constraints: Dict[str, Any],
        performance_history: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Evaluate and recommend strategy"""
        pass
```

## Key Frontend Files Detail

### 1. WebSocket Hook (`frontend/src/hooks/useWebSocket.ts`)

```typescript
/**
 * React hook for WebSocket connection management
 */
import { useEffect, useRef, useState, useCallback } from 'react';

interface UseWebSocketOptions {
  url: string;
  token: string;
  userId: string;
  onMessage?: (event: any) => void;
  onConnect?: () => void;
  onDisconnect?: () => void;
  onError?: (error: Event) => void;
}

export function useWebSocket(options: UseWebSocketOptions) {
  // Implementation
}
```

### 2. Agent State Context (`frontend/src/contexts/AgentStateContext.tsx`)

```typescript
/**
 * React context for managing agent state across components
 */
import React, { createContext, useContext, useState, useEffect } from 'react';

interface AgentStateContextValue {
  agents: Record<string, AgentInfo>;
  thoughts: ThoughtEvent[];
  decisions: DecisionEvent[];
  updateAgentState: (agentId: string, newState: AgentExecutionState) => void;
}

export function AgentStateProvider({ children }: { children: React.ReactNode }) {
  // Implementation
}
```

### 3. Force Trade Panel (`frontend/src/components/force-trade/ForceTradePanel.tsx`)

```typescript
/**
 * Force trade execution panel component
 */
import React, { useState } from 'react';
import { useForceTrade } from '@/hooks/useForceTrade';

export function ForceTradePanel() {
  // Implementation
}
```

## Environment Configuration

### Backend `.env.example`

```bash
# Application
APP_ENV=development
APP_NAME=HyperYield
API_BASE_URL=http://localhost:8000
DEBUG=true

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/hyperyield
DATABASE_POOL_SIZE=20

# Redis
REDIS_URL=redis://localhost:6379/0
REDIS_CACHE_TTL=60

# MultiversX
MULTIVERSX_NETWORK=devnet
MULTIVERSX_API_URL=https://devnet-api.multiversx.com
WALLET_MNEMONIC=your-wallet-mnemonic-here

# Azure OpenAI
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com
AZURE_OPENAI_DEPLOYMENT=gpt-4
AZURE_OPENAI_API_VERSION=2024-02-15-preview

# DEX APIs
XEXCHANGE_API_URL=https://api.multiversx.com/exchanges/xexchange
JEWELSWAP_API_URL=https://api.jewelswap.io
AUTOSCALE_API_URL=https://api.autoscale.io

# Security
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

# WebSocket
WEBSOCKET_PING_INTERVAL=30
WEBSOCKET_MAX_CONNECTIONS_PER_USER=5

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json

# Rate Limiting
FORCE_TRADE_RATE_LIMIT=5
FORCE_TRADE_RATE_LIMIT_WINDOW=300
```

### Frontend `.env.local.example`

```bash
# API
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws

# Auth
NEXT_PUBLIC_AUTH_ENABLED=true

# Feature Flags
NEXT_PUBLIC_FORCE_TRADE_ENABLED=true
NEXT_PUBLIC_STRATEGY_SWITCHING_ENABLED=true

# Analytics
NEXT_PUBLIC_ANALYTICS_ENABLED=false
```

## Development Workflow

### 1. Local Development Setup

```bash
# Clone repository
git clone https://github.com/your-org/hyperyield.git
cd hyperyield

# Setup backend
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements-dev.txt
cp .env.example .env
# Edit .env with your configuration

# Setup database
alembic upgrade head
python scripts/seed_db.py

# Run backend
uvicorn src.main:app --reload --port 8000

# In a new terminal, setup frontend
cd frontend
npm install
cp .env.local.example .env.local
# Edit .env.local

# Run frontend
npm run dev
```

### 2. Running Tests

```bash
# Backend tests
cd backend
pytest tests/ -v --cov=src --cov-report=html

# Frontend tests
cd frontend
npm run test
npm run test:coverage
```

### 3. Building for Production

```bash
# Backend
cd backend
pip install -r requirements.txt
# Run with gunicorn or similar

# Frontend
cd frontend
npm run build
npm run start
```

## Deployment Structure

```
production/
├── docker-compose.prod.yml
├── nginx/
│   ├── nginx.conf
│   └── ssl/
├── backend/
│   └── Dockerfile
├── frontend/
│   └── Dockerfile
├── postgresql/
│   └── init.sql
└── redis/
    └── redis.conf
```

## Documentation Maintenance

Keep these docs updated as the system evolves:
1. Architecture diagrams in `/docs/architecture/`
2. API specifications in `/docs/api/`
3. Integration guides in `/docs/integration/`
4. Developer guides in `/docs/guides/`

## Best Practices

1. **Separation of Concerns**: Keep agents, services, and API logic separate
2. **Type Safety**: Use TypedDict (Python) and TypeScript for type safety
3. **Testing**: Write tests for all critical paths
4. **Documentation**: Keep inline docs and markdown docs in sync
5. **Version Control**: Use meaningful commit messages and branch names
6. **Code Review**: Require PR reviews before merging
7. **CI/CD**: Automate testing and deployment

## Conclusion

This file structure provides:
- Clear separation of concerns
- Scalable organization
- Easy navigation
- Logical grouping of related functionality
- Testability
- Documentation discoverability

As the project grows, maintain this structure and create subdirectories as needed while keeping the overall organization consistent.
