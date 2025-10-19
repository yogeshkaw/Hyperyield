# HyperYield Multi-Agent Trading System - Architecture Documentation

## Overview

This directory contains comprehensive architecture documentation for the HyperYield multi-agent trading system with real-time visibility, dynamic strategy switching, and manual trade execution capabilities.

## Documentation Structure

### Core Architecture Documents

1. **[System Architecture Overview](./03-system-architecture-overview.md)**
   - High-level system architecture
   - Core components and their interactions
   - Technology stack decisions
   - Deployment architecture
   - Non-functional requirements
   - **Start here for a complete system overview**

2. **[Agent Communication Protocol](./04-agent-communication-protocol.md)**
   - Event-based communication between agents
   - Message types and schemas
   - Event bus architecture
   - Agent state management
   - Error handling and recovery

3. **[WebSocket Event Schema](./05-websocket-event-schema.md)**
   - Real-time communication layer
   - WebSocket connection management
   - Client-server message formats
   - Event broadcasting architecture
   - Frontend integration examples

4. **[Strategy Switching Design](./06-strategy-switching-design.md)**
   - Dynamic strategy selection logic
   - Decision tree for strategy evaluation
   - Market condition analysis
   - Strategy suitability scoring
   - Switch execution workflow

5. **[Force Trade Workflow](./07-force-trade-workflow.md)**
   - Manual trade execution system
   - Pre-flight validation checks
   - User confirmation workflow
   - Safety mechanisms
   - Integration with agent system

6. **[Agent Visibility System](./08-agent-visibility-system.md)**
   - Real-time agent state monitoring
   - Thought stream visualization
   - Decision history tracking
   - Frontend component architecture
   - Performance optimizations

7. **[Data Flow Diagrams](./09-data-flow-diagrams.md)**
   - End-to-end data flows
   - Trading workflow diagrams
   - Strategy switching flows
   - Force trade execution flows
   - Error handling patterns

8. **[File Structure Recommendations](./10-file-structure-recommendations.md)**
   - Complete project organization
   - Backend structure
   - Frontend structure
   - Configuration files
   - Development workflow

### Supporting Documents

9. **[Multi-Agent Architecture](./02-multi-agent-architecture.md)** (Existing)
   - LangGraph agent system
   - Agent descriptions and responsibilities
   - Workflow coordination
   - Testing strategy

## Quick Start Guide

### For New Developers

1. **Start with**: [System Architecture Overview](./03-system-architecture-overview.md) to understand the overall system
2. **Then read**: [Agent Communication Protocol](./04-agent-communication-protocol.md) to understand how agents communicate
3. **Next**: [WebSocket Event Schema](./05-websocket-event-schema.md) to understand real-time updates
4. **Finally**: [File Structure Recommendations](./10-file-structure-recommendations.md) to navigate the codebase

### For Frontend Developers

1. [WebSocket Event Schema](./05-websocket-event-schema.md) - How to connect and receive events
2. [Agent Visibility System](./08-agent-visibility-system.md) - UI components and state management
3. [Force Trade Workflow](./07-force-trade-workflow.md) - Manual trade interface
4. [File Structure Recommendations](./10-file-structure-recommendations.md) - Frontend code organization

### For Backend Developers

1. [System Architecture Overview](./03-system-architecture-overview.md) - Backend architecture
2. [Agent Communication Protocol](./04-agent-communication-protocol.md) - Event bus implementation
3. [Strategy Switching Design](./06-strategy-switching-design.md) - Strategy logic
4. [Data Flow Diagrams](./09-data-flow-diagrams.md) - Data processing flows
5. [File Structure Recommendations](./10-file-structure-recommendations.md) - Backend code organization

### For System Architects

1. [System Architecture Overview](./03-system-architecture-overview.md) - Complete architecture
2. [Data Flow Diagrams](./09-data-flow-diagrams.md) - System data flows
3. [Strategy Switching Design](./06-strategy-switching-design.md) - Strategy switching logic
4. [Multi-Agent Architecture](./02-multi-agent-architecture.md) - Agent system design

## Key Features Documented

### 1. Real-Time Agent Visibility
- **What**: Live monitoring of agent thinking, analysis, and decision-making
- **Where**: [Agent Visibility System](./08-agent-visibility-system.md), [WebSocket Event Schema](./05-websocket-event-schema.md)
- **How**: Event-driven updates via WebSocket to React frontend

### 2. Dynamic Strategy Switching
- **What**: Automatic switching between trading strategies based on market conditions
- **Where**: [Strategy Switching Design](./06-strategy-switching-design.md), [Data Flow Diagrams](./09-data-flow-diagrams.md)
- **How**: Continuous market monitoring + decision tree evaluation + weighted scoring

### 3. Force Trade System
- **What**: Manual trade execution with safety checks for demo/testing
- **Where**: [Force Trade Workflow](./07-force-trade-workflow.md), [Data Flow Diagrams](./09-data-flow-diagrams.md)
- **How**: User input → validation → confirmation → agent integration → execution

### 4. Agent Communication
- **What**: Structured communication between agents and to clients
- **Where**: [Agent Communication Protocol](./04-agent-communication-protocol.md)
- **How**: Central event bus with typed message schemas

## Architecture Principles

### 1. Event-Driven Architecture
All components communicate through events, enabling:
- Loose coupling between components
- Real-time updates to multiple clients
- Easy addition of new subscribers
- Audit trail of all system events

### 2. Observable Agents
Every agent emits events about its state and thoughts:
- State transitions (idle → thinking → analyzing → deciding)
- Thought processes during analysis
- Decisions with rationale and confidence
- Communication with other agents

### 3. Strategy Pattern
Trading strategies are pluggable and swappable:
- Each strategy has a defined profile
- Strategies can be evaluated and scored independently
- Runtime strategy switching without system restart
- Historical performance tracking per strategy

### 4. Safety First
Multiple layers of validation and safety:
- Pre-flight validation for all trades
- User confirmation for manual trades
- Risk agent validation
- Rate limiting and permission checks
- Comprehensive error handling

### 5. Real-Time First
System designed for real-time updates:
- WebSocket for instant communication
- Event broadcasting to all connected clients
- Optimized for low latency updates
- Efficient state synchronization

## Technology Stack Summary

### Backend
- **Framework**: FastAPI (async Python web framework)
- **Agent System**: LangGraph (agent workflow orchestration)
- **LLM Integration**: Azure OpenAI (agent intelligence)
- **Database**: PostgreSQL (persistent storage)
- **Cache**: Redis (real-time state and caching)
- **Blockchain**: MultiversX SDK (transaction execution)

### Frontend
- **Framework**: React 18+ with Next.js
- **Real-time**: WebSocket API
- **State Management**: React Context / Zustand
- **Styling**: TailwindCSS
- **Charts**: Recharts
- **Type Safety**: TypeScript

### Infrastructure
- **Containerization**: Docker
- **Orchestration**: Docker Compose
- **Reverse Proxy**: Nginx
- **CI/CD**: GitHub Actions

## Implementation Roadmap

### Phase 1: Core Agent System (Weeks 1-2)
- Implement observable agent base class
- Set up event bus infrastructure
- Create market analysis agent with visibility
- Implement basic WebSocket broadcasting

### Phase 2: Real-Time Visibility (Weeks 3-4)
- Build agent communication protocol
- Implement WebSocket event schema
- Create frontend components for agent monitoring
- Add thought stream and decision history

### Phase 3: Strategy Switching (Weeks 5-6)
- Implement strategy evaluator
- Build decision tree logic
- Add strategy switching coordination
- Create strategy performance tracking

### Phase 4: Force Trade System (Weeks 7-8)
- Implement force trade validation
- Build confirmation workflow
- Add force trade API endpoints
- Create force trade UI panel

### Phase 5: Integration & Testing (Weeks 9-10)
- End-to-end integration testing
- Load testing for WebSocket connections
- Strategy switching backtesting
- Security audit

### Phase 6: Production Deployment (Weeks 11-12)
- Production environment setup
- Monitoring and alerting configuration
- Documentation finalization
- User training and rollout

## Monitoring & Observability

### Key Metrics to Track
1. **Agent Performance**
   - Execution time per agent
   - Success/failure rates
   - Decision quality scores

2. **WebSocket Health**
   - Active connections count
   - Message throughput (messages/second)
   - Latency percentiles (p50, p95, p99)

3. **Strategy Performance**
   - Win rate per strategy
   - Average profit per trade
   - Strategy switch frequency
   - Time spent in each strategy

4. **System Health**
   - API response times
   - Database query performance
   - Cache hit rates
   - Error rates

### Logging Strategy
- Structured logging (JSON format)
- Distributed tracing with correlation IDs
- Centralized log aggregation
- Log retention policies

## Security Considerations

### Authentication & Authorization
- JWT-based authentication for API and WebSocket
- Permission-based access control for force trades
- Role-based access for system features

### Input Validation
- Strict validation of all user inputs
- Sanitization of trade parameters
- Rate limiting on all endpoints

### Data Protection
- Encryption in transit (TLS/SSL)
- Sensitive data encryption at rest
- Secure key management
- Audit logging of all operations

## Testing Strategy

### Unit Tests
- Test individual agent logic
- Test strategy evaluation algorithms
- Test validation functions
- Test event bus operations

### Integration Tests
- Test complete agent workflows
- Test WebSocket event flow
- Test force trade execution
- Test strategy switching

### End-to-End Tests
- Test full trading workflow
- Test user interactions
- Test error recovery
- Test performance under load

## Contributing

When adding new features or modifying architecture:

1. **Update Documentation**: Keep these docs in sync with code changes
2. **Follow Patterns**: Use established architectural patterns
3. **Add Tests**: Ensure adequate test coverage
4. **Review Process**: Submit PRs for architectural changes
5. **Maintain Types**: Keep TypeScript/Python type definitions updated

## Questions & Support

For architecture questions or clarifications:

1. Check relevant documentation in this directory
2. Review code examples in `/backend/examples/` and `/frontend/examples/`
3. Check GitHub issues for similar questions
4. Create new issue with `architecture` label

## Version History

- **v1.0** (2025-10-19): Initial architecture documentation
  - System architecture overview
  - Agent communication protocol
  - WebSocket event schema
  - Strategy switching design
  - Force trade workflow
  - Agent visibility system
  - Data flow diagrams
  - File structure recommendations

## Related Documentation

- [API Specification](../api/openapi.yaml)
- [Database Schema](../specifications/04-database-schema.md)
- [Development Setup Guide](../guides/DEVELOPMENT_SETUP.md)
- [Deployment Guide](../guides/DEPLOYMENT.md)
- [Azure OpenAI Integration](../integration/AZURE_OPENAI_IMPLEMENTATION.md)

---

**Last Updated**: 2025-10-19
**Maintained By**: System Architecture Team
**Next Review**: 2025-11-19
