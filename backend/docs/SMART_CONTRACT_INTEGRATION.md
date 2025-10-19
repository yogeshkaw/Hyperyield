# Smart Contract Integration Guide

Integration guide for connecting the HyperYield backend with the MultiversX agent permissions smart contract.

## Overview

The agent permissions smart contract provides on-chain verification and audit trail for AI agent permissions. The backend integrates with the contract to:

1. **Store permissions on-chain** after Civic verification
2. **Validate trades** against blockchain-enforced limits
3. **Enable instant revocation** through smart contract calls
4. **Maintain audit trail** via blockchain events

## Architecture

```
┌─────────────────┐         ┌──────────────────┐         ┌──────────────────┐
│   Frontend UI   │────────▶│  Backend API     │────────▶│ Smart Contract   │
│                 │         │                  │         │  (MultiversX)    │
└─────────────────┘         └──────────────────┘         └──────────────────┘
                                    │                             │
                                    │                             │
                                    ▼                             ▼
                            ┌──────────────────┐         ┌──────────────────┐
                            │   PostgreSQL     │         │   Blockchain     │
                            │   (Off-chain)    │         │   (On-chain)     │
                            └──────────────────┘         └──────────────────┘
```

## Setup

### 1. Install MultiversX SDK

```bash
# Install mxpy (MultiversX Python CLI)
pip install multiversx-sdk-cli

# Verify installation
mxpy --version
```

### 2. Configure Backend

Add to `backend/.env`:

```env
# MultiversX Configuration
MULTIVERSX_NETWORK=devnet  # or mainnet
MULTIVERSX_GATEWAY=https://devnet-gateway.multiversx.com
MULTIVERSX_CONTRACT_ADDRESS=erd1qqqqqqqqqqqqqpgq...

# Optional: For backend signing (if needed)
MULTIVERSX_WALLET_PEM=/path/to/wallet.pem
```

### 3. Update MultiversX Service

Update `backend/src/services/multiversx.py`:

```python
class MultiversXService:
    def __init__(self):
        self.network = settings.MULTIVERSX_NETWORK
        self.gateway = settings.MULTIVERSX_GATEWAY
        self.contract_address = settings.MULTIVERSX_CONTRACT_ADDRESS

        # Initialize contract proxy
        self.contract = ContractProxy(
            address=self.contract_address,
            gateway=self.gateway
        )

    async def grant_permission_on_chain(
        self,
        user_address: str,
        agent_id: str,
        credential_id: str,
        credential_data: dict,
        max_trade_size: int,
        max_daily_volume: int,
        max_slippage: int,
        stop_loss: int,
        max_leverage: int,
        duration_seconds: int
    ) -> str:
        """
        Grant permission on smart contract.
        Returns blockchain transaction hash.
        """
        # Encode credential data as JSON string
        credential_json = json.dumps(credential_data)

        # Build transaction
        tx = self.contract.call(
            "grantPermission",
            [
                agent_id.encode(),
                credential_id.encode(),
                credential_json.encode(),
                max_trade_size,
                max_daily_volume,
                max_slippage,
                stop_loss,
                max_leverage,
                duration_seconds
            ],
            gas_limit=10_000_000
        )

        # User must sign this transaction on frontend
        # For backend automation, use PEM file

        return tx.hash

    async def validate_permission_on_chain(
        self,
        permission_id: int,
        trade_amount: int
    ) -> bool:
        """
        Validate permission against blockchain limits.
        Returns True if valid, False otherwise.
        """
        result = await self.contract.query(
            "validatePermission",
            [permission_id, trade_amount]
        )

        return bool(result[0])

    async def revoke_permission_on_chain(
        self,
        user_address: str,
        permission_id: int
    ) -> str:
        """
        Revoke permission on smart contract.
        Returns transaction hash.
        """
        tx = self.contract.call(
            "revokePermission",
            [permission_id],
            gas_limit=5_000_000
        )

        return tx.hash

    async def get_permission_from_chain(
        self,
        permission_id: int
    ) -> Optional[dict]:
        """
        Query permission from blockchain.
        """
        result = await self.contract.query(
            "getPermission",
            [permission_id]
        )

        if not result:
            return None

        # Parse permission struct
        permission = {
            "id": result[0],
            "user_address": result[1],
            "agent_id": result[2],
            "credential_id": result[3],
            "credential_data": json.loads(result[4]),
            "max_trade_size": result[5],
            "max_daily_volume": result[6],
            "max_slippage": result[7],
            "stop_loss": result[8],
            "max_leverage": result[9],
            "granted_at": result[10],
            "expires_at": result[11],
            "revoked": result[12],
            "revoked_at": result[13],
            "daily_volume_used": result[14],
            "last_volume_reset": result[15]
        }

        return permission
```

## Integration Points

### 1. Permission Grant Flow

**Endpoint**: `POST /api/permissions/grant`

```python
@router.post("/grant")
async def grant_permission(
    request: GrantPermissionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    mvx: MultiversXService = Depends(get_multiversx_service)
):
    # 1. Create permission in database
    permission = Permission(...)
    db.add(permission)
    await db.commit()

    # 2. Store on blockchain
    tx_hash = await mvx.grant_permission_on_chain(
        user_address=current_user.wallet_address,
        agent_id=str(request.agent_id),
        credential_id=permission.credential_id,
        credential_data=permission.credential,
        max_trade_size=int(request.max_trade_size * 10**18),
        max_daily_volume=int(request.max_daily_volume * 10**18),
        max_slippage=int(request.max_slippage * 10000),
        stop_loss=int(request.stop_loss * 10000),
        max_leverage=int(request.max_leverage * 100),
        duration_seconds=request.duration_hours * 3600
    )

    # 3. Update with blockchain tx
    permission.blockchain_tx = tx_hash
    await db.commit()

    return permission
```

### 2. Trade Validation Flow

**Before executing any trade**:

```python
async def validate_trade(
    permission: Permission,
    trade_amount: Decimal,
    mvx: MultiversXService
) -> bool:
    # Convert to wei (18 decimals)
    amount_wei = int(trade_amount * 10**18)

    # Validate on blockchain
    is_valid = await mvx.validate_permission_on_chain(
        permission_id=permission.id,
        trade_amount=amount_wei
    )

    if not is_valid:
        logger.warning(
            "Trade validation failed on blockchain",
            permission_id=permission.id,
            amount=trade_amount
        )
        return False

    return True
```

### 3. Permission Revocation Flow

**Endpoint**: `POST /api/permissions/{id}/revoke`

```python
@router.post("/{permission_id}/revoke")
async def revoke_permission(
    permission_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    mvx: MultiversXService = Depends(get_multiversx_service)
):
    # 1. Get permission
    permission = await db.get(Permission, permission_id)

    # 2. Revoke on blockchain
    tx_hash = await mvx.revoke_permission_on_chain(
        user_address=current_user.wallet_address,
        permission_id=permission.id
    )

    # 3. Update database
    permission.revoked = True
    permission.revoked_at = datetime.now(timezone.utc)
    permission.blockchain_tx_revoke = tx_hash
    await db.commit()

    # 4. Stop any running agents
    await stop_agents_with_permission(permission_id)

    return {"message": "Permission revoked", "tx_hash": tx_hash}
```

### 4. Event Monitoring

Monitor blockchain events for audit trail:

```python
async def monitor_blockchain_events():
    """
    Background task to monitor smart contract events.
    """
    while True:
        # Get latest events
        events = await mvx.get_contract_events(
            event_names=["permissionGranted", "permissionRevoked"]
        )

        for event in events:
            if event.name == "permissionGranted":
                await handle_permission_granted(event)
            elif event.name == "permissionRevoked":
                await handle_permission_revoked(event)

        # Poll every 6 seconds (MultiversX block time)
        await asyncio.sleep(6)

async def handle_permission_granted(event):
    """
    Log blockchain permission grant event.
    """
    logger.info(
        "Blockchain permission granted",
        permission_id=event.topics[0],
        user=event.topics[1],
        agent=event.topics[2],
        tx_hash=event.tx_hash
    )

async def handle_permission_revoked(event):
    """
    Handle blockchain permission revocation.
    """
    permission_id = event.topics[0]

    # Update database if not already revoked
    permission = await db.get(Permission, permission_id)
    if not permission.revoked:
        permission.revoked = True
        permission.revoked_at = datetime.fromtimestamp(event.timestamp)
        await db.commit()

    logger.info(
        "Blockchain permission revoked",
        permission_id=permission_id,
        tx_hash=event.tx_hash
    )
```

## Deployment Workflow

### Development (Devnet)

1. **Deploy contract to devnet**:
```bash
cd contracts/agent-permissions/interaction
./devnet.snippets.sh build
./devnet.snippets.sh deploy
```

2. **Update backend config**:
```bash
export MULTIVERSX_CONTRACT_ADDRESS="erd1qqqq..."
```

3. **Test integration**:
```bash
# Grant permission via API
curl -X POST http://localhost:8000/api/permissions/grant \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"agent_id": "...", ...}'

# Verify on blockchain
./devnet.snippets.sh get_permission 1
```

### Production (Mainnet)

1. **Audit contract code**
2. **Deploy to mainnet**
3. **Update backend with mainnet contract address**
4. **Enable event monitoring**
5. **Set up alerting for revocations**

## Testing

### Unit Tests

Test smart contract interactions:

```python
@pytest.mark.asyncio
async def test_grant_permission_on_chain():
    mvx = MultiversXService()

    tx_hash = await mvx.grant_permission_on_chain(
        user_address="erd1...",
        agent_id="agent_123",
        credential_id="vc:test:123",
        credential_data={"test": "data"},
        max_trade_size=100 * 10**18,
        max_daily_volume=5000 * 10**18,
        max_slippage=100,
        stop_loss=500,
        max_leverage=100,
        duration_seconds=86400
    )

    assert tx_hash
    assert len(tx_hash) == 64  # Valid transaction hash
```

### Integration Tests

Test full workflow:

```python
@pytest.mark.asyncio
async def test_full_permission_workflow():
    # 1. Grant permission (creates on-chain)
    response = await client.post("/api/permissions/grant", ...)
    permission_id = response.json()["id"]

    # 2. Validate permission works
    is_valid = await mvx.validate_permission_on_chain(permission_id, 50 * 10**18)
    assert is_valid

    # 3. Revoke permission
    await client.post(f"/api/permissions/{permission_id}/revoke")

    # 4. Validation should now fail
    is_valid = await mvx.validate_permission_on_chain(permission_id, 50 * 10**18)
    assert not is_valid
```

## Error Handling

Handle common blockchain errors:

```python
try:
    tx_hash = await mvx.grant_permission_on_chain(...)
except InsufficientGasError:
    raise HTTPException(
        status_code=500,
        detail="Insufficient gas for blockchain transaction"
    )
except ContractCallFailedError as e:
    logger.error("Smart contract call failed", error=str(e))
    raise HTTPException(
        status_code=500,
        detail="Failed to create permission on blockchain"
    )
except NetworkError:
    raise HTTPException(
        status_code=503,
        detail="Blockchain network unavailable"
    )
```

## Best Practices

1. **Dual Storage**: Store permissions in both database and blockchain
   - Database: Fast queries and filtering
   - Blockchain: Immutable audit trail and enforcement

2. **Transaction Confirmation**: Wait for blockchain confirmation
   - Devnet: ~6 seconds
   - Mainnet: ~6 seconds
   - Use transaction watchers for reliability

3. **Gas Management**:
   - Estimate gas before transactions
   - Set appropriate gas limits
   - Monitor gas prices

4. **Error Recovery**:
   - Retry failed transactions
   - Handle network outages gracefully
   - Maintain database consistency

5. **Monitoring**:
   - Track blockchain events
   - Alert on revocations
   - Monitor gas costs
   - Log all contract interactions

## Security Considerations

1. **Private Keys**: Never store PEM files in code or database
2. **User Signing**: Let users sign transactions from frontend when possible
3. **Rate Limiting**: Prevent blockchain spam
4. **Input Validation**: Validate all inputs before blockchain calls
5. **Audit Logging**: Log all smart contract interactions

---

**Status**: Ready for integration once contract is deployed
**Next Steps**: Deploy contract to devnet and test integration
