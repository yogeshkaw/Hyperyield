# HyperYield - API Contracts & Data Models

## REST API Endpoints

### Authentication & User Management

#### POST /api/auth/register
**Description**: Register new user with Civic verification

**Request**:
```json
{
  "email": "user@example.com",
  "civic_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
  "wallet_address": "erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th"
}
```

**Response** (200):
```json
{
  "user_id": "usr_abc123",
  "email": "user@example.com",
  "wallet_address": "erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th",
  "civic_verified": true,
  "created_at": "2025-10-09T12:00:00Z",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

#### POST /api/auth/login
**Description**: Login with Civic credentials

**Request**:
```json
{
  "email": "user@example.com",
  "civic_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response** (200):
```json
{
  "user_id": "usr_abc123",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 3600
}
```

### Agent Permissions

#### POST /api/permissions/grant
**Description**: Grant agent permissions with scoped credentials

**Request**:
```json
{
  "agent_id": "agent_xyz789",
  "permissions": {
    "max_trade_size": 5000,
    "max_daily_volume": 20000,
    "allowed_protocols": ["xExchange", "JewelSwap"],
    "allowed_actions": ["swap", "provide_liquidity", "stake"],
    "allowed_tokens": ["EGLD", "USDC", "MEX"],
    "risk_limits": {
      "max_slippage": 0.02,
      "stop_loss": 0.15,
      "max_leverage": 1.0
    }
  },
  "duration_hours": 24
}
```

**Response** (200):
```json
{
  "permission_id": "perm_def456",
  "agent_id": "agent_xyz789",
  "user_id": "usr_abc123",
  "credential": {
    "id": "cred_ghi789",
    "type": "VerifiableCredential",
    "issuer": "did:civic:hyperyield",
    "issued_at": "2025-10-09T12:00:00Z",
    "expires_at": "2025-10-10T12:00:00Z",
    "proof": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9..."
  },
  "blockchain_tx": "0xabc123...",
  "status": "active"
}
```

#### DELETE /api/permissions/{permission_id}/revoke
**Description**: Revoke agent permissions immediately

**Response** (200):
```json
{
  "permission_id": "perm_def456",
  "status": "revoked",
  "revoked_at": "2025-10-09T14:30:00Z",
  "blockchain_tx": "0xdef456..."
}
```

#### GET /api/permissions
**Description**: Get all active permissions for user

**Response** (200):
```json
{
  "permissions": [
    {
      "permission_id": "perm_def456",
      "agent_id": "agent_xyz789",
      "granted_at": "2025-10-09T12:00:00Z",
      "expires_at": "2025-10-10T12:00:00Z",
      "status": "active",
      "usage": {
        "trades_executed": 15,
        "volume_used": 4500,
        "volume_remaining": 15500
      }
    }
  ]
}
```

### Agent Operations

#### POST /api/agent/start
**Description**: Start agent with specific strategy

**Request**:
```json
{
  "strategy": "dca",
  "strategy_params": {
    "token_pair": "EGLD/USDC",
    "amount_per_interval": 100,
    "interval_seconds": 3600,
    "total_rounds": 24
  },
  "permission_id": "perm_def456"
}
```

**Response** (200):
```json
{
  "agent_session_id": "session_jkl012",
  "status": "running",
  "started_at": "2025-10-09T12:00:00Z",
  "next_action_at": "2025-10-09T13:00:00Z",
  "websocket_url": "wss://api.hyperyield.io/ws/session_jkl012"
}
```

#### POST /api/agent/stop
**Description**: Stop running agent

**Request**:
```json
{
  "agent_session_id": "session_jkl012"
}
```

**Response** (200):
```json
{
  "agent_session_id": "session_jkl012",
  "status": "stopped",
  "stopped_at": "2025-10-09T15:30:00Z",
  "summary": {
    "duration_seconds": 12600,
    "trades_executed": 12,
    "total_volume": 1200,
    "pnl": 45.5,
    "pnl_pct": 3.79
  }
}
```

#### GET /api/agent/status/{session_id}
**Description**: Get current agent status

**Response** (200):
```json
{
  "agent_session_id": "session_jkl012",
  "status": "running",
  "current_state": "waiting_for_next_interval",
  "last_action": {
    "type": "swap",
    "timestamp": "2025-10-09T14:00:00Z",
    "result": "success"
  },
  "next_action": {
    "type": "swap",
    "scheduled_at": "2025-10-09T15:00:00Z"
  },
  "metrics": {
    "trades_executed": 14,
    "trades_success": 14,
    "trades_failed": 0,
    "avg_execution_time": 6.2
  }
}
```

### Portfolio & Analytics

#### GET /api/portfolio
**Description**: Get current portfolio holdings

**Response** (200):
```json
{
  "wallet_address": "erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th",
  "last_updated": "2025-10-09T15:30:00Z",
  "balances": [
    {
      "token": "EGLD",
      "balance": 125.45,
      "value_usd": 5018.0,
      "price_usd": 40.0
    },
    {
      "token": "USDC",
      "balance": 3250.0,
      "value_usd": 3250.0,
      "price_usd": 1.0
    }
  ],
  "liquidity_positions": [
    {
      "pool": "EGLD-USDC",
      "protocol": "xExchange",
      "lp_tokens": 150.0,
      "value_usd": 3000.0,
      "apy": 32.5,
      "rewards_pending": 12.5
    }
  ],
  "farming_positions": [
    {
      "farm": "EGLD-MEX",
      "protocol": "JewelSwap",
      "staked_value_usd": 2000.0,
      "apy": 45.8,
      "rewards_pending": 25.0,
      "days_staked": 15
    }
  ],
  "total_value_usd": 13543.5
}
```

#### GET /api/analytics/performance
**Description**: Get performance analytics

**Query Params**:
- `period`: 24h, 7d, 30d, all
- `strategy`: dca, grid, yield_optimizer, arbitrage

**Response** (200):
```json
{
  "period": "7d",
  "strategy": "dca",
  "metrics": {
    "total_pnl": 245.5,
    "total_pnl_pct": 4.5,
    "total_volume": 5450.0,
    "trade_count": 42,
    "win_rate": 0.857,
    "avg_trade_size": 129.76,
    "avg_profit_per_trade": 5.85,
    "sharpe_ratio": 1.82,
    "max_drawdown": -0.08
  },
  "daily_breakdown": [
    {
      "date": "2025-10-03",
      "pnl": 32.5,
      "volume": 780.0,
      "trades": 6
    }
  ],
  "benchmark_comparison": {
    "strategy_return": 4.5,
    "hodl_return": 2.1,
    "outperformance": 2.4
  }
}
```

### Market Data

#### GET /api/market/prices
**Description**: Get current prices for token pairs

**Query Params**:
- `pairs`: EGLD/USDC,MEX/EGLD (comma-separated)

**Response** (200):
```json
{
  "prices": [
    {
      "pair": "EGLD/USDC",
      "price": 40.25,
      "change_24h": 2.5,
      "volume_24h": 1250000.0,
      "liquidity": 5000000.0,
      "timestamp": "2025-10-09T15:30:00Z"
    }
  ]
}
```

#### GET /api/market/opportunities
**Description**: Get current trading opportunities

**Response** (200):
```json
{
  "opportunities": [
    {
      "type": "arbitrage",
      "pair": "EGLD/USDC",
      "buy_location": {
        "protocol": "xExchange",
        "shard": 0,
        "price": 40.10
      },
      "sell_location": {
        "protocol": "xExchange",
        "shard": 1,
        "price": 40.60
      },
      "profit_potential": 1.22,
      "confidence": 0.89,
      "estimated_execution_time": 12,
      "risk_level": "low"
    },
    {
      "type": "yield_farming",
      "pool": "EGLD-MEX",
      "protocol": "JewelSwap",
      "current_apy": 48.5,
      "recommended_amount": 1000,
      "risk_level": "medium"
    }
  ]
}
```

### Transaction History

#### GET /api/transactions
**Description**: Get transaction history

**Query Params**:
- `limit`: 10-100 (default: 50)
- `offset`: pagination offset
- `status`: success, pending, failed
- `type`: swap, liquidity, stake, unstake

**Response** (200):
```json
{
  "transactions": [
    {
      "tx_id": "tx_mno345",
      "tx_hash": "0xabc123...",
      "type": "swap",
      "status": "success",
      "timestamp": "2025-10-09T14:30:00Z",
      "from_token": "USDC",
      "from_amount": 100.0,
      "to_token": "EGLD",
      "to_amount": 2.48,
      "expected_amount": 2.50,
      "slippage": 0.008,
      "gas_used": 10500000,
      "gas_cost_usd": 0.0042,
      "protocol": "xExchange",
      "shard": 0,
      "agent_session_id": "session_jkl012"
    }
  ],
  "pagination": {
    "total": 142,
    "limit": 50,
    "offset": 0,
    "has_more": true
  }
}
```

## WebSocket API

### Connection
```
wss://api.hyperyield.io/ws/{session_id}?token={access_token}
```

### Message Types

#### Agent Status Updates
```json
{
  "type": "agent_status",
  "data": {
    "session_id": "session_jkl012",
    "status": "running",
    "current_state": "analyzing_market",
    "timestamp": "2025-10-09T15:30:00Z"
  }
}
```

#### Market Analysis
```json
{
  "type": "market_analysis",
  "data": {
    "agent": "market_analysis",
    "market_state": "bullish",
    "opportunities": [
      {
        "type": "arbitrage",
        "pair": "EGLD/USDC",
        "profit_potential": 1.25,
        "confidence": 0.87
      }
    ],
    "timestamp": "2025-10-09T15:30:15Z"
  }
}
```

#### Trade Execution
```json
{
  "type": "trade_execution",
  "data": {
    "trade_id": "trade_pqr678",
    "status": "executing",
    "action": "swap",
    "from_token": "USDC",
    "amount": 100.0,
    "to_token": "EGLD",
    "expected_output": 2.50,
    "timestamp": "2025-10-09T15:30:30Z"
  }
}
```

#### Trade Result
```json
{
  "type": "trade_result",
  "data": {
    "trade_id": "trade_pqr678",
    "status": "success",
    "tx_hash": "0xdef456...",
    "actual_output": 2.48,
    "slippage": 0.008,
    "execution_time": 6.2,
    "pnl": 0.5,
    "timestamp": "2025-10-09T15:30:36Z"
  }
}
```

#### Price Update
```json
{
  "type": "price_update",
  "data": {
    "pair": "EGLD/USDC",
    "price": 40.35,
    "change": 0.10,
    "change_pct": 0.25,
    "volume_1h": 125000.0,
    "timestamp": "2025-10-09T15:30:00Z"
  }
}
```

#### Error
```json
{
  "type": "error",
  "data": {
    "code": "INSUFFICIENT_LIQUIDITY",
    "message": "Not enough liquidity for trade size",
    "severity": "warning",
    "recoverable": true,
    "timestamp": "2025-10-09T15:30:45Z"
  }
}
```

## Data Models

### User
```typescript
interface User {
  id: string;
  email: string;
  wallet_address: string;
  civic_verified: boolean;
  civic_did: string;
  created_at: Date;
  last_login: Date;
  settings: UserSettings;
}

interface UserSettings {
  notifications_enabled: boolean;
  email_alerts: boolean;
  risk_tolerance: 'low' | 'medium' | 'high';
  default_slippage: number;
  preferred_protocols: string[];
}
```

### Permission
```typescript
interface Permission {
  id: string;
  user_id: string;
  agent_id: string;
  granted_at: Date;
  expires_at: Date;
  revoked: boolean;
  revoked_at?: Date;

  max_trade_size: number;
  max_daily_volume: number;
  allowed_protocols: string[];
  allowed_actions: string[];
  allowed_tokens: string[];

  risk_limits: {
    max_slippage: number;
    stop_loss: number;
    max_leverage: number;
  };

  credential: VerifiableCredential;
  blockchain_tx: string;
}
```

### AgentSession
```typescript
interface AgentSession {
  id: string;
  user_id: string;
  agent_id: string;
  permission_id: string;

  strategy: 'dca' | 'grid' | 'yield_optimizer' | 'arbitrage';
  strategy_params: Record<string, any>;

  status: 'running' | 'paused' | 'stopped' | 'error';
  started_at: Date;
  stopped_at?: Date;

  metrics: {
    trades_executed: number;
    trades_success: number;
    trades_failed: number;
    total_volume: number;
    total_pnl: number;
    avg_execution_time: number;
  };
}
```

### Trade
```typescript
interface Trade {
  id: string;
  session_id: string;
  user_id: string;

  type: 'swap' | 'add_liquidity' | 'remove_liquidity' | 'stake' | 'unstake' | 'claim';
  status: 'pending' | 'executing' | 'success' | 'failed';

  from_token: string;
  from_amount: number;
  to_token: string;
  to_amount: number;
  expected_amount: number;

  protocol: string;
  shard: number;

  tx_hash?: string;
  block_height?: number;
  timestamp: Date;
  execution_time?: number;

  slippage: number;
  gas_used?: number;
  gas_cost_usd?: number;

  pnl?: number;
  pnl_pct?: number;
}
```

### MarketData
```typescript
interface MarketData {
  pair: string;
  price: number;
  change_24h: number;
  change_pct_24h: number;
  volume_24h: number;
  liquidity: number;
  apy?: number;
  timestamp: Date;
}
```

### Opportunity
```typescript
interface Opportunity {
  type: 'arbitrage' | 'yield_farming' | 'rebalance';
  pair?: string;
  pool?: string;
  protocol: string;

  profit_potential: number;
  confidence: number;
  risk_level: 'low' | 'medium' | 'high';

  details: Record<string, any>;
  estimated_execution_time: number;

  detected_at: Date;
  expires_at?: Date;
}
```

## Error Codes

```typescript
enum ErrorCode {
  // Authentication
  INVALID_CREDENTIALS = 'AUTH001',
  CIVIC_VERIFICATION_FAILED = 'AUTH002',
  TOKEN_EXPIRED = 'AUTH003',

  // Permissions
  PERMISSION_DENIED = 'PERM001',
  PERMISSION_EXPIRED = 'PERM002',
  PERMISSION_REVOKED = 'PERM003',
  TRADE_SIZE_EXCEEDED = 'PERM004',
  DAILY_VOLUME_EXCEEDED = 'PERM005',

  // Market
  INSUFFICIENT_LIQUIDITY = 'MKT001',
  SLIPPAGE_TOO_HIGH = 'MKT002',
  PRICE_IMPACT_TOO_HIGH = 'MKT003',

  // Blockchain
  TRANSACTION_FAILED = 'BC001',
  INSUFFICIENT_BALANCE = 'BC002',
  NONCE_ERROR = 'BC003',
  GAS_ESTIMATION_FAILED = 'BC004',

  // Agent
  AGENT_NOT_RUNNING = 'AGT001',
  STRATEGY_ERROR = 'AGT002',
  RISK_CHECK_FAILED = 'AGT003',

  // System
  INTERNAL_ERROR = 'SYS001',
  SERVICE_UNAVAILABLE = 'SYS002',
  RATE_LIMIT_EXCEEDED = 'SYS003'
}
```
