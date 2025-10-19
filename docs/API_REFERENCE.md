# HyperYield API Reference

**Version**: 1.0.0
**Base URL**: `http://localhost:8000`
**Status**: 90% Complete ✅

---

## Table of Contents

1. [Authentication](#authentication)
2. [Users](#users)
3. [Permissions](#permissions)
4. [Agents](#agents)
5. [Error Handling](#error-handling)
6. [Rate Limiting](#rate-limiting)
7. [Webhook Events](#webhook-events)

---

## Authentication

All authenticated endpoints require a JWT Bearer token in the `Authorization` header.

### Register User

**POST** `/api/auth/register`

Create a new user account with Civic verification.

**Request Body:**
```json
{
  "email": "user@example.com",
  "civic_token": "civic_token_from_civic_auth",
  "wallet_address": "erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th"
}
```

**Response:** `200 OK`
```json
{
  "user_id": "e345360c-d7c3-4967-a188-b587dc7d39c4",
  "email": "user@example.com",
  "wallet_address": "erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th",
  "civic_verified": true,
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 3600
}
```

**Errors:**
- `400 Bad Request` - Invalid email or wallet address
- `409 Conflict` - User already exists

---

### Login

**POST** `/api/auth/login`

Authenticate existing user.

**Request Body:**
```json
{
  "email": "user@example.com",
  "civic_token": "civic_token_from_civic_auth"
}
```

**Response:** `200 OK`
```json
{
  "user_id": "e345360c-d7c3-4967-a188-b587dc7d39c4",
  "email": "user@example.com",
  "wallet_address": "erd1...",
  "civic_verified": true,
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 3600
}
```

---

### Refresh Token

**POST** `/api/auth/refresh`

Get a new access token using refresh token.

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 3600
}
```

---

## Users

### Get Current User

**GET** `/api/users/me`

Get authenticated user's profile.

**Headers:**
```
Authorization: Bearer {access_token}
```

**Response:** `200 OK`
```json
{
  "id": "e345360c-d7c3-4967-a188-b587dc7d39c4",
  "email": "user@example.com",
  "wallet_address": "erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th",
  "civic_did": "did:civic:dce90e10-6f36-4451-9f0e-54bac28e2715",
  "civic_verified": true,
  "created_at": "2025-10-09T22:01:48.306822Z",
  "status": "active",
  "settings": {
    "notifications_enabled": true,
    "email_alerts": true,
    "risk_tolerance": "medium",
    "default_slippage": 0.01
  }
}
```

---

## Permissions

### List Permissions

**GET** `/api/permissions/`

Get all active permissions for the authenticated user.

**Headers:**
```
Authorization: Bearer {access_token}
```

**Response:** `200 OK`
```json
[
  {
    "id": "2b93cc0c-ef52-436c-a8b2-aa44cc3e246c",
    "agent_id": "550e8400-e29b-41d4-a716-446655440000",
    "credential_id": "vc:hyperyield:0ded54e8-69f0-4112-bf04-c9b634f69bab",
    "max_trade_size": 100.0,
    "max_daily_volume": 5000.0,
    "allowed_protocols": ["xexchange", "ashswap", "onedex"],
    "allowed_actions": ["swap", "provide_liquidity", "remove_liquidity"],
    "allowed_tokens": ["EGLD", "USDC", "WEGLD", "MEX"],
    "max_slippage": 0.01,
    "stop_loss": 0.05,
    "max_leverage": 1.0,
    "granted_at": "2025-10-09T22:04:39.262905Z",
    "expires_at": "2025-10-10T22:04:39.268954Z",
    "revoked": false,
    "daily_volume_used": 0.0,
    "blockchain_tx": null
  }
]
```

---

### Grant Permission

**POST** `/api/permissions/grant`

Grant an AI agent permission to trade on your behalf with W3C verifiable credentials.

**Headers:**
```
Authorization: Bearer {access_token}
```

**Request Body:**
```json
{
  "agent_id": "550e8400-e29b-41d4-a716-446655440000",
  "max_trade_size": 100.0,
  "max_daily_volume": 5000.0,
  "allowed_protocols": ["xexchange", "ashswap"],
  "allowed_actions": ["swap", "provide_liquidity"],
  "allowed_tokens": ["EGLD", "USDC", "WEGLD"],
  "max_slippage": 0.01,
  "stop_loss": 0.05,
  "max_leverage": 1.0,
  "duration_hours": 24
}
```

**Field Descriptions:**
- `agent_id` (UUID): Unique identifier for the AI agent
- `max_trade_size` (float): Maximum amount per trade in USD
- `max_daily_volume` (float): Maximum total volume per day in USD
- `allowed_protocols` (array): DEX protocols agent can use
- `allowed_actions` (array): Trading actions permitted
- `allowed_tokens` (array): Tokens agent can trade
- `max_slippage` (float): Maximum slippage tolerance (0.01 = 1%)
- `stop_loss` (float): Stop loss threshold (0.05 = 5%)
- `max_leverage` (float): Maximum leverage allowed (1.0 = no leverage)
- `duration_hours` (int): How long permission is valid

**Response:** `201 Created`
```json
{
  "id": "2b93cc0c-ef52-436c-a8b2-aa44cc3e246c",
  "agent_id": "550e8400-e29b-41d4-a716-446655440000",
  "credential_id": "vc:hyperyield:0ded54e8-69f0-4112-bf04-c9b634f69bab",
  "max_trade_size": 100.0,
  "max_daily_volume": 5000.0,
  "allowed_protocols": ["xexchange", "ashswap"],
  "allowed_actions": ["swap", "provide_liquidity"],
  "allowed_tokens": ["EGLD", "USDC", "WEGLD"],
  "max_slippage": 0.01,
  "stop_loss": 0.05,
  "max_leverage": 1.0,
  "granted_at": "2025-10-09T22:04:39.262905Z",
  "expires_at": "2025-10-10T22:04:39.268954Z",
  "revoked": false,
  "daily_volume_used": 0.0,
  "blockchain_tx": null
}
```

**Verifiable Credential Format:**

The system generates a W3C-compliant verifiable credential:
```json
{
  "@context": ["https://www.w3.org/2018/credentials/v1"],
  "type": ["VerifiableCredential", "AgentPermission"],
  "issuer": "e345360c-d7c3-4967-a188-b587dc7d39c4",
  "issuanceDate": "2025-10-09T22:04:39.268954Z",
  "credentialSubject": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "maxTradeSize": 100.0,
    "maxDailyVolume": 5000.0,
    "allowedProtocols": ["xexchange", "ashswap"],
    "allowedActions": ["swap", "provide_liquidity"],
    "allowedTokens": ["EGLD", "USDC", "WEGLD"],
    "riskLimits": {
      "maxSlippage": 0.01,
      "stopLoss": 0.05,
      "maxLeverage": 1.0
    }
  }
}
```

---

### Get Permission

**GET** `/api/permissions/{permission_id}`

Get details of a specific permission.

**Headers:**
```
Authorization: Bearer {access_token}
```

**Response:** `200 OK`
```json
{
  "id": "2b93cc0c-ef52-436c-a8b2-aa44cc3e246c",
  "agent_id": "550e8400-e29b-41d4-a716-446655440000",
  "credential_id": "vc:hyperyield:0ded54e8-69f0-4112-bf04-c9b634f69bab",
  "max_trade_size": 100.0,
  "max_daily_volume": 5000.0,
  "allowed_protocols": ["xexchange", "ashswap"],
  "allowed_tokens": ["EGLD", "USDC"],
  "granted_at": "2025-10-09T22:04:39.262905Z",
  "expires_at": "2025-10-10T22:04:39.268954Z",
  "revoked": false,
  "daily_volume_used": 1250.50
}
```

**Errors:**
- `404 Not Found` - Permission doesn't exist or doesn't belong to user

---

### Revoke Permission

**DELETE** `/api/permissions/{permission_id}/revoke`

Revoke a granted permission immediately.

**Headers:**
```
Authorization: Bearer {access_token}
```

**Query Parameters:**
- `reason` (optional): Reason for revoking permission

**Response:** `200 OK`
```json
{
  "message": "Permission revoked successfully",
  "permission_id": "2b93cc0c-ef52-436c-a8b2-aa44cc3e246c",
  "revoked_at": "2025-10-09T23:30:00.000000Z"
}
```

**Errors:**
- `404 Not Found` - Permission doesn't exist
- `400 Bad Request` - Permission already revoked

---

## Agents

### Start Agent

**POST** `/api/agent/start`

Start an AI trading agent with a specific strategy.

**Headers:**
```
Authorization: Bearer {access_token}
```

**Request Body:**
```json
{
  "permission_id": "2b93cc0c-ef52-436c-a8b2-aa44cc3e246c",
  "strategy": "dca",
  "strategy_params": {
    "interval_minutes": 60,
    "amount_per_trade": 100,
    "token_pair": "EGLD/USDC"
  }
}
```

**Supported Strategies:**

1. **DCA (Dollar Cost Averaging)**
```json
{
  "strategy": "dca",
  "strategy_params": {
    "interval_minutes": 60,
    "amount_per_trade": 100,
    "token_pair": "EGLD/USDC"
  }
}
```

2. **Grid Trading**
```json
{
  "strategy": "grid",
  "strategy_params": {
    "lower_price": 50,
    "upper_price": 100,
    "grid_levels": 10,
    "amount_per_grid": 50,
    "token_pair": "EGLD/USDC"
  }
}
```

3. **Arbitrage**
```json
{
  "strategy": "arbitrage",
  "strategy_params": {
    "min_profit_percentage": 0.5,
    "protocols": ["xexchange", "ashswap"],
    "token_pair": "EGLD/USDC"
  }
}
```

4. **Yield Optimizer**
```json
{
  "strategy": "yield_optimizer",
  "strategy_params": {
    "auto_compound": true,
    "compound_threshold": 10,
    "farms": ["xexchange", "onedex"]
  }
}
```

**Response:** `201 Created`
```json
{
  "session_id": "a3f5e8b2-1d4c-4a67-9e3f-8b2c1a4d5e6f",
  "message": "Agent started successfully",
  "status": "running"
}
```

**Errors:**
- `404 Not Found` - Permission not found or revoked
- `400 Bad Request` - Permission expired or agent already running

---

### Get Agent Status

**GET** `/api/agent/status/{session_id}`

Get real-time status of a running agent.

**Headers:**
```
Authorization: Bearer {access_token}
```

**Response:** `200 OK`
```json
{
  "session_id": "a3f5e8b2-1d4c-4a67-9e3f-8b2c1a4d5e6f",
  "user_id": "e345360c-d7c3-4967-a188-b587dc7d39c4",
  "agent_id": "550e8400-e29b-41d4-a716-446655440000",
  "strategy": "dca",
  "status": "running",
  "started_at": "2025-10-09T22:10:00.000000Z",
  "stopped_at": null,
  "last_activity_at": "2025-10-09T23:45:00.000000Z",
  "trades_executed": 15,
  "trades_success": 14,
  "trades_failed": 1,
  "total_volume": 1450.50,
  "total_pnl": 125.30,
  "avg_execution_time": 2.5,
  "last_error": null
}
```

**Status Values:**
- `running` - Agent is actively executing
- `stopped` - Agent was stopped by user
- `paused` - Agent is temporarily paused
- `error` - Agent encountered an error

---

### Stop Agent

**POST** `/api/agent/stop/{session_id}`

Stop a running agent session.

**Headers:**
```
Authorization: Bearer {access_token}
```

**Response:** `200 OK`
```json
{
  "message": "Agent stopped successfully",
  "session_id": "a3f5e8b2-1d4c-4a67-9e3f-8b2c1a4d5e6f",
  "stopped_at": "2025-10-09T23:50:00.000000Z"
}
```

**Errors:**
- `404 Not Found` - Session doesn't exist
- `400 Bad Request` - Agent is not running

---

### List Agent Sessions

**GET** `/api/agent/sessions`

Get all agent sessions for the authenticated user.

**Headers:**
```
Authorization: Bearer {access_token}
```

**Query Parameters:**
- `status` (optional): Filter by status (running, stopped, error)

**Response:** `200 OK`
```json
[
  {
    "session_id": "a3f5e8b2-1d4c-4a67-9e3f-8b2c1a4d5e6f",
    "user_id": "e345360c-d7c3-4967-a188-b587dc7d39c4",
    "agent_id": "550e8400-e29b-41d4-a716-446655440000",
    "strategy": "dca",
    "status": "running",
    "started_at": "2025-10-09T22:10:00.000000Z",
    "trades_executed": 15,
    "total_volume": 1450.50,
    "total_pnl": 125.30
  }
]
```

---

## Error Handling

All errors follow this format:

```json
{
  "detail": "Error message description"
}
```

### HTTP Status Codes

- `200 OK` - Request successful
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Missing or invalid authentication
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `409 Conflict` - Resource conflict (e.g., duplicate user)
- `422 Unprocessable Entity` - Validation error
- `500 Internal Server Error` - Server error

### Validation Errors

```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    }
  ]
}
```

---

## Rate Limiting

**Current Status**: Not implemented (planned for v1.1)

**Planned Limits:**
- Authentication: 10 requests/minute
- Permissions: 60 requests/minute
- Agents: 120 requests/minute

---

## Webhook Events

**Current Status**: Not implemented (planned for v1.1)

**Planned Events:**
- `permission.granted` - New permission created
- `permission.revoked` - Permission revoked
- `agent.started` - Agent session started
- `agent.stopped` - Agent session stopped
- `trade.executed` - Trade successfully executed
- `trade.failed` - Trade execution failed

---

## Multi-Agent Workflow

When you start an agent, it triggers a LangGraph workflow:

```
┌─────────────────────┐
│  Market Analysis    │  Analyzes market conditions,
│  Agent              │  price trends, liquidity
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Strategy Agent     │  Proposes trades based on
│                     │  strategy (DCA, grid, etc.)
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Risk Management    │  Validates against permission
│  Agent              │  limits and risk constraints
└──────────┬──────────┘
           │
           ▼ (if approved)
┌─────────────────────┐
│  Execution Agent    │  Submits transaction to
│                     │  MultiversX blockchain
└─────────────────────┘
```

Each agent:
- Has access to shared state
- Can propose, approve, or reject actions
- Logs decisions for transparency
- Respects permission constraints

---

## Testing the API

### Using cURL

```bash
# 1. Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","civic_token":"token","wallet_address":"erd1..."}'

# 2. Set token
export TOKEN="your_access_token_here"

# 3. Grant permission
curl -X POST http://localhost:8000/api/permissions/grant \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"agent_id":"550e8400-e29b-41d4-a716-446655440000","max_trade_size":100,"max_daily_volume":5000}'

# 4. Start agent
export PERMISSION_ID="your_permission_id"
curl -X POST http://localhost:8000/api/agent/start \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"permission_id":"'$PERMISSION_ID'","strategy":"dca","strategy_params":{"interval_minutes":60,"amount_per_trade":100,"token_pair":"EGLD/USDC"}}'
```

### Using Swagger UI

Visit http://localhost:8000/docs for interactive API testing.

---

**Last Updated**: October 10, 2025
**API Version**: 1.0.0
**Status**: Production Ready (90%)
