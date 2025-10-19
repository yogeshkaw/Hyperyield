# HyperYield - Security & Identity Architecture

## Overview

HyperYield implements multi-layer security architecture combining biometric verification, blockchain-based audit trails, and cryptographic permission delegation.

## Identity Architecture

### Decentralized Identifiers (DIDs)

#### User DID
```json
{
  "@context": "https://www.w3.org/ns/did/v1",
  "id": "did:civic:user_abc123",
  "authentication": [
    {
      "id": "did:civic:user_abc123#key-1",
      "type": "Ed25519VerificationKey2020",
      "controller": "did:civic:user_abc123",
      "publicKeyMultibase": "z6MkpTHR8VNsBxYAAWHut2Geadd9jSwuBV8xRoAnwWsdvktH"
    }
  ],
  "service": [
    {
      "id": "did:civic:user_abc123#wallet",
      "type": "MultiversXWallet",
      "serviceEndpoint": "erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th"
    }
  ],
  "created": "2025-10-09T12:00:00Z",
  "updated": "2025-10-09T12:00:00Z"
}
```

#### Agent DID
```json
{
  "@context": "https://www.w3.org/ns/did/v1",
  "id": "did:hyperyield:agent_xyz789",
  "controller": "did:civic:user_abc123",
  "authentication": [
    {
      "id": "did:hyperyield:agent_xyz789#key-1",
      "type": "Ed25519VerificationKey2020",
      "controller": "did:hyperyield:agent_xyz789",
      "publicKeyMultibase": "z6MknGc3ocHs3zdPiJbnaaqDi58NGb4pk1Sp9WxWufuXSdxf"
    }
  ],
  "capability": [
    {
      "id": "did:hyperyield:agent_xyz789#trading",
      "type": "TradingCapability",
      "delegatedFrom": "did:civic:user_abc123",
      "constraints": {
        "maxTradeSize": 5000,
        "allowedProtocols": ["xExchange", "JewelSwap"]
      }
    }
  ],
  "created": "2025-10-09T12:00:00Z"
}
```

### Verifiable Credentials

#### Permission Credential Schema
```json
{
  "@context": [
    "https://www.w3.org/2018/credentials/v1",
    "https://hyperyield.io/credentials/v1"
  ],
  "id": "https://hyperyield.io/credentials/perm_def456",
  "type": ["VerifiableCredential", "TradingPermissionCredential"],
  "issuer": "did:civic:user_abc123",
  "issuanceDate": "2025-10-09T12:00:00Z",
  "expirationDate": "2025-10-10T12:00:00Z",
  "credentialSubject": {
    "id": "did:hyperyield:agent_xyz789",
    "permissions": {
      "maxTradeSize": {
        "amount": 5000,
        "currency": "USD"
      },
      "maxDailyVolume": {
        "amount": 20000,
        "currency": "USD"
      },
      "allowedProtocols": ["xExchange", "JewelSwap"],
      "allowedActions": ["swap", "provide_liquidity", "stake"],
      "allowedTokens": ["EGLD", "USDC", "MEX"],
      "riskLimits": {
        "maxSlippage": 0.02,
        "stopLoss": 0.15,
        "maxLeverage": 1.0
      }
    },
    "revocationRegistry": "https://hyperyield.io/revocation/registry_123"
  },
  "proof": {
    "type": "Ed25519Signature2020",
    "created": "2025-10-09T12:00:00Z",
    "verificationMethod": "did:civic:user_abc123#key-1",
    "proofPurpose": "assertionMethod",
    "proofValue": "z5xQqxZ1pnb7xkf8wHjZ..."
  }
}
```

#### Civic Biometric Verification Credential
```json
{
  "@context": [
    "https://www.w3.org/2018/credentials/v1",
    "https://civic.com/credentials/v1"
  ],
  "id": "https://civic.com/credentials/bio_ghi789",
  "type": ["VerifiableCredential", "BiometricVerificationCredential"],
  "issuer": "did:civic:verifier",
  "issuanceDate": "2025-10-09T11:00:00Z",
  "credentialSubject": {
    "id": "did:civic:user_abc123",
    "biometricVerification": {
      "method": "facialRecognition",
      "livenessCheck": true,
      "documentVerification": "passport",
      "trustScore": 0.98
    }
  },
  "proof": {
    "type": "Ed25519Signature2020",
    "created": "2025-10-09T11:00:00Z",
    "verificationMethod": "did:civic:verifier#key-1",
    "proofPurpose": "assertionMethod",
    "proofValue": "z3kHxZ2qnc8ylg9xHkA..."
  }
}
```

## Permission Delegation Flow

### 1. User Authentication
```
User → Civic App (Biometric Scan) → Civic Server (Verify)
                                          ↓
                              Generate Civic VC with DID
                                          ↓
                              Return to HyperYield
                                          ↓
                         Create HyperYield User Account
                              Link to MultiversX Wallet
```

### 2. Agent Authorization
```
User Requests Agent Activation
    ↓
Define Permission Parameters (UI)
    ↓
Generate Permission VC
    - Issuer: User's DID
    - Subject: Agent's DID
    - Constraints: Trade limits, protocols, etc.
    ↓
Sign VC with User's Private Key
    ↓
Submit to Smart Contract (MultiversX)
    - Record on blockchain for audit trail
    ↓
Agent Receives VC
    - Store in secure memory
    - Use for transaction authorization
```

### 3. Trade Authorization Check
```
Agent Proposes Trade
    ↓
Risk Management Agent Validates:
    1. Check VC not expired
    2. Check VC not revoked (registry check)
    3. Validate trade size <= maxTradeSize
    4. Validate daily volume not exceeded
    5. Validate token in allowedTokens
    6. Validate protocol in allowedProtocols
    7. Validate slippage <= maxSlippage
    ↓
If ALL checks pass:
    - Execution Agent signs transaction
    - Submit to MultiversX
    - Record in audit trail
Else:
    - Reject trade
    - Notify user
    - Log reason
```

### 4. Revocation
```
User Clicks "Revoke Permission"
    ↓
Update Revocation Registry (on-chain)
    - Add credential ID to revoked list
    - Timestamp revocation
    ↓
Agent's Next Action:
    - Check credential validity
    - Query revocation registry
    - Detect revocation → STOP all operations
    ↓
Graceful Shutdown:
    - Cancel pending trades
    - Return funds to user wallet
    - Log final state
```

## Cryptographic Security

### Key Management

#### User Keys
```python
# User's private key (NEVER stored on server)
# Managed by MultiversX Web Wallet or Ledger

from multiversx_sdk import UserSigner, Mnemonic

# Generate new wallet (user-side only)
mnemonic = Mnemonic.generate()
user_signer = UserSigner.from_mnemonic(mnemonic)
user_address = user_signer.get_address()

# Sign permission grant
permission_vc = create_permission_vc(...)
signature = user_signer.sign(json.dumps(permission_vc))
```

#### Agent Keys
```python
# Agent's private key (server-side, encrypted at rest)
# Generated per user-agent session

from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization

# Generate agent key pair
private_key = ed25519.Ed25519PrivateKey.generate()
public_key = private_key.public_key()

# Encrypt private key with user-derived key
encrypted_private_key = encrypt_with_kdf(
    private_key,
    user_password_hash,
    salt=user_id
)

# Store encrypted key in database
store_agent_key(agent_id, encrypted_private_key)
```

#### Key Rotation
```python
# Rotate agent keys every 7 days or on user request

def rotate_agent_keys(agent_id: str, user_id: str):
    # Generate new key pair
    new_private_key = ed25519.Ed25519PrivateKey.generate()
    new_public_key = new_private_key.public_key()

    # Update DID document with new key
    update_agent_did(agent_id, new_public_key)

    # Encrypt and store new private key
    encrypted_key = encrypt_with_kdf(new_private_key, user_password_hash, user_id)
    store_agent_key(agent_id, encrypted_key)

    # Invalidate old key
    revoke_old_key(agent_id, old_key_id)

    # Notify user
    send_notification(user_id, "Agent keys rotated successfully")
```

### Transaction Signing

#### Delegated Signing
```python
from multiversx_sdk import Transaction, Address

def create_delegated_transaction(
    agent_private_key: ed25519.Ed25519PrivateKey,
    user_address: str,
    trade_params: dict,
    permission_vc: dict
) -> Transaction:
    """
    Agent signs transaction on behalf of user
    Transaction includes reference to permission VC
    """

    # Validate permission before signing
    if not validate_permission(permission_vc, trade_params):
        raise PermissionError("Trade violates permission constraints")

    # Create transaction
    tx = Transaction(
        sender=Address.from_bech32(user_address),
        receiver=Address.from_bech32(trade_params["dex_address"]),
        gas_limit=trade_params["gas_limit"],
        data=build_trade_data(trade_params),
        chain_id="D"  # Devnet
    )

    # Agent signs with delegated authority
    tx_bytes = tx.serialize_for_signing()
    signature = agent_private_key.sign(tx_bytes)
    tx.signature = signature.hex()

    # Attach permission proof
    tx.metadata = {
        "permission_vc_id": permission_vc["id"],
        "permission_proof": permission_vc["proof"]["proofValue"]
    }

    return tx
```

## Audit Trail

### Blockchain-Based Audit

All critical actions recorded on MultiversX blockchain:

```rust
// Smart contract events for audit trail

#[event("permissionGranted")]
fn permission_granted_event(
    &self,
    #[indexed] user: &ManagedAddress,
    #[indexed] agent: &ManagedAddress,
    permission_id: &ManagedBuffer,
    valid_until: u64
);

#[event("tradeExecuted")]
fn trade_executed_event(
    &self,
    #[indexed] user: &ManagedAddress,
    #[indexed] agent: &ManagedAddress,
    trade_id: &ManagedBuffer,
    token_in: &TokenIdentifier,
    amount_in: &BigUint,
    token_out: &TokenIdentifier,
    amount_out: &BigUint,
    timestamp: u64
);

#[event("permissionRevoked")]
fn permission_revoked_event(
    &self,
    #[indexed] user: &ManagedAddress,
    #[indexed] agent: &ManagedAddress,
    permission_id: &ManagedBuffer,
    revoked_at: u64
);
```

### Off-Chain Audit Log

PostgreSQL database for detailed audit trail:

```sql
CREATE TABLE audit_log (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP NOT NULL DEFAULT NOW(),
    user_id VARCHAR(255) NOT NULL,
    agent_id VARCHAR(255),
    action_type VARCHAR(50) NOT NULL,
    action_details JSONB NOT NULL,
    blockchain_tx VARCHAR(255),
    ip_address INET,
    user_agent TEXT,
    INDEX idx_user_timestamp (user_id, timestamp),
    INDEX idx_action_type (action_type),
    INDEX idx_blockchain_tx (blockchain_tx)
);

-- Example entries

INSERT INTO audit_log (user_id, agent_id, action_type, action_details, blockchain_tx)
VALUES (
    'usr_abc123',
    'agent_xyz789',
    'PERMISSION_GRANTED',
    '{"permission_id": "perm_def456", "max_trade_size": 5000, "duration_hours": 24}',
    '0xabc123...'
);

INSERT INTO audit_log (user_id, agent_id, action_type, action_details, blockchain_tx)
VALUES (
    'usr_abc123',
    'agent_xyz789',
    'TRADE_EXECUTED',
    '{"trade_id": "trade_ghi789", "from_token": "USDC", "from_amount": 100, "to_token": "EGLD", "to_amount": 2.48}',
    '0xdef456...'
);

INSERT INTO audit_log (user_id, agent_id, action_type, action_details, blockchain_tx)
VALUES (
    'usr_abc123',
    'agent_xyz789',
    'PERMISSION_REVOKED',
    '{"permission_id": "perm_def456", "reason": "user_requested"}',
    '0xghi789...'
);
```

## Security Best Practices

### 1. Secure Communication

```python
# All API communication over HTTPS/WSS
# TLS 1.3 minimum

from fastapi import FastAPI, HTTPSRedirectMiddleware

app = FastAPI()
app.add_middleware(HTTPSRedirectMiddleware)

# WebSocket secure connection
import ssl

ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ssl_context.load_cert_chain('cert.pem', 'key.pem')
```

### 2. Input Validation

```python
from pydantic import BaseModel, validator, confloat, conint

class TradeRequest(BaseModel):
    from_token: str
    to_token: str
    amount: confloat(gt=0, le=1_000_000)  # Max 1M
    max_slippage: confloat(ge=0, le=0.1)  # Max 10%

    @validator('from_token', 'to_token')
    def validate_token(cls, v):
        # Whitelist of allowed tokens
        allowed_tokens = ['EGLD', 'USDC', 'MEX', 'JEW']
        if v not in allowed_tokens:
            raise ValueError(f"Token {v} not allowed")
        return v
```

### 3. Rate Limiting

```python
from fastapi_limiter import FastAPILimiter
from fastapi_limiter.depends import RateLimiter

@app.post("/api/agent/start", dependencies=[Depends(RateLimiter(times=5, seconds=60))])
async def start_agent(...):
    # Max 5 agent starts per minute per user
    pass

@app.post("/api/permissions/grant", dependencies=[Depends(RateLimiter(times=10, seconds=3600))])
async def grant_permissions(...):
    # Max 10 permission grants per hour per user
    pass
```

### 4. SQL Injection Prevention

```python
# Use parameterized queries ALWAYS

import asyncpg

async def get_user_trades(user_id: str, limit: int):
    # ✅ CORRECT: Parameterized query
    query = "SELECT * FROM trades WHERE user_id = $1 LIMIT $2"
    trades = await db.fetch(query, user_id, limit)

    # ❌ WRONG: String concatenation
    # query = f"SELECT * FROM trades WHERE user_id = '{user_id}' LIMIT {limit}"

    return trades
```

### 5. Secret Management

```python
# Use environment variables or secret manager
# NEVER hardcode secrets

import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
JWT_SECRET = os.getenv("JWT_SECRET")
CIVIC_API_KEY = os.getenv("CIVIC_API_KEY")

# Use AWS Secrets Manager or HashiCorp Vault in production
import boto3

secrets_client = boto3.client('secretsmanager')
secret = secrets_client.get_secret_value(SecretId='hyperyield/prod/db')
```

### 6. XSS Prevention

```python
from fastapi.responses import JSONResponse
from html import escape

@app.get("/api/user/profile")
async def get_profile(user_id: str):
    # Sanitize all user input before returning
    user = await get_user(user_id)

    return JSONResponse({
        "email": escape(user.email),
        "name": escape(user.name)
    })
```

## Incident Response

### Security Incident Protocol

```python
class SecurityIncident:
    """
    Handle security incidents
    """

    @staticmethod
    async def handle_unauthorized_access(user_id: str, ip_address: str):
        # 1. Revoke all active sessions
        await revoke_all_sessions(user_id)

        # 2. Revoke all agent permissions
        await revoke_all_permissions(user_id)

        # 3. Lock account
        await lock_account(user_id)

        # 4. Notify user
        await send_security_alert(user_id, "Unauthorized access detected")

        # 5. Log incident
        await log_security_incident({
            "type": "UNAUTHORIZED_ACCESS",
            "user_id": user_id,
            "ip_address": ip_address,
            "timestamp": datetime.now(),
            "actions_taken": ["revoke_sessions", "revoke_permissions", "lock_account"]
        })

        # 6. Alert security team
        await alert_security_team(f"Unauthorized access for user {user_id}")

    @staticmethod
    async def handle_suspicious_trade(trade_id: str, reason: str):
        trade = await get_trade(trade_id)

        # 1. Cancel trade if pending
        if trade.status == "pending":
            await cancel_trade(trade_id)

        # 2. Pause agent
        await pause_agent(trade.session_id)

        # 3. Notify user
        await send_alert(trade.user_id, f"Suspicious trade detected: {reason}")

        # 4. Log incident
        await log_security_incident({
            "type": "SUSPICIOUS_TRADE",
            "trade_id": trade_id,
            "reason": reason,
            "user_id": trade.user_id,
            "timestamp": datetime.now()
        })
```

## Compliance

### California SB1120 Compliance

- **Human Review Mandate**: All trades require pre-authorization via user-granted permissions
- **Audit Trail**: Complete blockchain-based record of all agent actions
- **Revocation Capability**: Instant permission withdrawal by user

### GDPR Compliance

```python
@app.delete("/api/user/data")
async def delete_user_data(user_id: str):
    """
    Right to erasure (GDPR Article 17)
    """
    # 1. Revoke all permissions
    await revoke_all_permissions(user_id)

    # 2. Delete personal data
    await delete_user(user_id)

    # 3. Anonymize audit logs (keep for compliance, remove PII)
    await anonymize_audit_logs(user_id)

    # 4. Return confirmation
    return {"status": "deleted", "user_id": user_id}
```

## Penetration Testing Checklist

- [ ] SQL injection attacks
- [ ] XSS attacks
- [ ] CSRF attacks
- [ ] Authentication bypass
- [ ] Authorization bypass
- [ ] Rate limiting bypass
- [ ] API key exposure
- [ ] Smart contract vulnerabilities
- [ ] Replay attacks
- [ ] Man-in-the-middle attacks
- [ ] DDoS resistance
- [ ] Secrets exposure in logs
