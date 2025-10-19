# HyperYield - System Architecture Overview

## Executive Summary

HyperYield is an autonomous DeFi yield farming agent on MultiversX with biometric identity verification. It leverages 6-second finality and $0.001 transaction fees to enable high-frequency micro-strategies impossible on expensive chains.

## System Components

### 1. Identity & Authentication Layer
- **Civic Biometric Verification**: User identity verification via Civic Auth
- **Verifiable Credentials**: Time-limited, scope-limited permissions
- **Permission Management**: Granular control over agent capabilities
- **Revocation System**: Real-time credential revocation

### 2. Multi-Agent System (LangGraph)
- **Market Analysis Agent**: Monitors DEX prices, APYs, market conditions
- **Strategy Agent**: Executes DCA, grid trading, yield optimization
- **Risk Management Agent**: Position sizing, stop losses, risk assessment
- **Execution Agent**: Submits transactions to MultiversX blockchain

### 3. MultiversX Integration
- **ESDT Token Management**: Handle token transfers and swaps
- **xExchange DEX**: Primary DEX for swaps and liquidity
- **JewelSwap/Autoscale**: Yield farming protocol integration
- **Smart Contracts**: Agent authorization and audit trail

### 4. Data & State Management
- **PostgreSQL**: User profiles, permissions, transaction history
- **LangGraph State**: Agent coordination and workflow state
- **Redis**: Real-time price caching and session management
- **Vector DB**: Strategy patterns and market analysis

### 5. Frontend Dashboard
- **Next.js Application**: Real-time monitoring dashboard
- **Vercel AI SDK**: Streaming agent status updates
- **Real-time Charts**: Price movements, P&L, performance metrics
- **Permission Controls**: Grant/revoke agent permissions

### 6. Deployment Infrastructure
- **lttle.cloud**: Sub-10ms cold start for price alerts
- **MultiversX Testnet/Mainnet**: Blockchain deployment
- **Civic Auth Services**: Identity verification infrastructure

## Key Technical Innovations

### 1. Biometric-Bound Agent Authorization
Agent actions are cryptographically linked to verified human identity through Verifiable Credentials.

### 2. Sub-Credential Delegation
Users issue time-limited, scope-limited permissions to agents:
- Max trade size: $5,000
- Duration: 24 hours
- Allowed protocols: xExchange, JewelSwap
- Risk parameters: Max slippage, stop loss levels

### 3. High-Frequency Micro-Strategies
MultiversX's $0.001 fees enable profitable micro-rebalancing:
- Rebalance every 30 seconds if needed
- Cross-shard arbitrage
- Gas-efficient grid trading
- Micro-compounding yield strategies

### 4. Cross-Shard Arbitrage
Exploits MultiversX's sharding for price discrepancies between execution shards.

### 5. Regulatory-Ready Audit Trail
Full blockchain-based audit trail addressing California SB1120 (human review mandate for AI financial decisions).

## Data Flow

```
User Registration
    ↓
Civic Biometric Verification → Verifiable Credential
    ↓
User Grants Agent Permissions (scoped, time-limited)
    ↓
Multi-Agent System Activates:
    - Market Analysis Agent monitors prices
    - Strategy Agent identifies opportunities
    - Risk Management Agent validates trade parameters
    - Execution Agent submits to MultiversX
    ↓
Transaction Execution on MultiversX:
    - ESDT token transfers
    - DEX swaps (xExchange)
    - Yield farming (JewelSwap)
    - Audit trail recorded on-chain
    ↓
Real-time Dashboard Updates:
    - P&L tracking
    - Trade history
    - Performance metrics
    - Risk exposure
    ↓
User Reviews and Adjusts Permissions
```

## Security Architecture

### Authentication Flow
1. User authenticates via Civic (biometric verification)
2. System generates DID (Decentralized Identifier) for agent
3. User issues Verifiable Credential with permissions
4. Agent receives credential with cryptographic proof
5. All agent actions verified against credential

### Permission Model
```json
{
  "userId": "did:civic:user123",
  "agentId": "did:civic:agent456",
  "permissions": {
    "maxTradeSize": 5000,
    "maxDailyVolume": 20000,
    "allowedProtocols": ["xExchange", "JewelSwap"],
    "allowedActions": ["swap", "provide_liquidity", "stake"],
    "riskLimits": {
      "maxSlippage": 0.02,
      "stopLoss": 0.15,
      "maxLeverage": 1.0
    }
  },
  "validity": {
    "notBefore": "2025-10-09T00:00:00Z",
    "notAfter": "2025-10-10T00:00:00Z"
  },
  "revocable": true
}
```

### Revocation System
- User can revoke permissions instantly
- Agent checks credential validity before each trade
- Blockchain-based revocation registry
- Grace period for in-flight transactions

## Technology Stack

### Backend
- **LangGraph**: Multi-agent orchestration
- **LangChain**: Agent tooling and chains
- **Python 3.11+**: Core implementation
- **FastAPI**: REST API server
- **WebSockets**: Real-time updates

### Blockchain
- **MultiversX SDK**: Blockchain interaction
- **xExchange API**: DEX integration
- **Smart Contracts (Rust)**: Agent authorization logic

### Identity
- **Civic Auth**: User verification
- **DIDs (Decentralized Identifiers)**: Agent identity
- **Verifiable Credentials**: Permission delegation

### Data & Caching
- **PostgreSQL**: Primary database
- **Redis**: Caching and session management
- **Vector DB (Pinecone)**: Strategy pattern storage

### Frontend
- **Next.js 14**: React framework
- **TypeScript**: Type safety
- **Vercel AI SDK**: Streaming updates
- **TailwindCSS**: Styling
- **Chart.js**: Data visualization

### Deployment
- **lttle.cloud**: Agent deployment
- **Vercel**: Frontend hosting
- **Docker**: Containerization
- **GitHub Actions**: CI/CD

## Performance Targets

- **Agent Response Time**: < 100ms for market analysis
- **Trade Execution**: < 10 seconds end-to-end
- **Price Update Frequency**: Real-time (WebSocket)
- **Dashboard Latency**: < 50ms for UI updates
- **System Uptime**: 99.9% availability
- **Transaction Cost**: < $0.01 per rebalance

## Scalability Considerations

### Agent Scaling
- Multiple strategy agents per user
- Agent pool for high-demand periods
- Horizontal scaling via lttle.cloud

### Blockchain Scaling
- MultiversX sharding: 30 shards = 30x parallelism
- Cross-shard transaction batching
- Gas optimization strategies

### Database Scaling
- Read replicas for analytics queries
- Time-series data partitioning
- Redis caching layer for hot data

## Risk Management

### Technical Risks
- **Smart Contract Bugs**: Extensive testing, audits
- **API Failures**: Retry logic, fallback endpoints
- **Network Issues**: Transaction timeout handling
- **Agent Hallucinations**: Multi-agent consensus required

### Financial Risks
- **Position Limits**: Enforced at agent level
- **Stop Losses**: Automatic exit on breach
- **Slippage Protection**: Max 2% slippage
- **Liquidity Checks**: Validate before large trades

### Security Risks
- **Key Management**: Hardware security modules
- **Credential Theft**: Short-lived credentials
- **Replay Attacks**: Nonce-based protection
- **Smart Contract Exploits**: Formal verification

## Compliance & Regulatory

### California SB1120 Compliance
- Human review mandate: All trades require user pre-authorization
- Audit trail: Complete blockchain record
- Revocation capability: Instant permission withdrawal

### Financial Regulations
- KYC/AML: Civic identity verification
- Transaction limits: Per-user position caps
- Reporting: Export trade history for tax purposes

### Data Privacy
- GDPR compliance: User data deletion
- Encryption: At-rest and in-transit
- Access controls: Role-based permissions

## Success Metrics

### User Metrics
- Daily Active Users (DAU)
- Average trade frequency
- User retention rate
- Permission grant/revoke ratio

### Performance Metrics
- Average APY achieved
- Win rate vs HODL strategy
- Gas efficiency (cost per profit)
- Slippage vs expected

### Technical Metrics
- Agent uptime
- Transaction success rate
- API response times
- Error rates

### Business Metrics
- Total Value Locked (TVL)
- Trading volume
- Fee revenue
- User acquisition cost

## Future Enhancements

### Phase 2 (Post-Hackathon)
- Multi-chain support (Ethereum, BSC, Polygon)
- Advanced strategies (options, perpetuals)
- Social trading (copy successful agents)
- DAO governance for strategy parameters

### Phase 3 (Production)
- Institutional features (API access)
- White-label solutions
- Mobile app (iOS/Android)
- Advanced analytics dashboard

## References

- MultiversX Documentation: https://docs.multiversx.com
- Civic Auth: https://docs.civic.com
- LangGraph: https://langchain-ai.github.io/langgraph
- xExchange: https://xexchange.com
