# Force Trade Workflow Design

## Overview

The Force Trade system allows manual trade execution for demonstration and testing purposes while maintaining safety checks and integration with the existing agent workflow. This document describes the complete workflow, validation logic, and implementation details.

## Force Trade Workflow

### High-Level Flow

```
User Input → Validation → Confirmation → Injection → Risk Check → Execution → Feedback
    │           │             │            │            │            │           │
    ▼           ▼             ▼            ▼            ▼            ▼           ▼
┌────────┐ ┌────────┐ ┌──────────┐ ┌─────────┐ ┌────────┐ ┌─────────┐ ┌────────┐
│ Force  │→│ Pre-   │→│ User     │→│ Create  │→│ Risk   │→│ Execute │→│ Update │
│ Trade  │ │ Flight │ │ Confirms │ │ Approved│ │ Agent  │ │ on      │ │ UI     │
│ Panel  │ │ Checks │ │ Trade    │ │ Trade   │ │ Checks │ │ Chain   │ │ & DB   │
└────────┘ └────────┘ └──────────┘ └─────────┘ └────────┘ └─────────┘ └────────┘
                │                                    │            │
                │ (Rejection)                        │            │
                ▼                                    ▼            ▼
           ┌─────────┐                          ┌────────┐  ┌────────┐
           │ Error   │                          │ Reject │  │ Failed │
           │ Message │                          │ Trade  │  │ Trade  │
           └─────────┘                          └────────┘  └────────┘
```

## Detailed Workflow Steps

### Step 1: User Initiates Force Trade

**UI Component**: Force Trade Panel

**User Input**:
```typescript
interface ForceTradeInput {
  action: TradeAction;
  from_token: string;
  to_token: string;
  amount: number;
  dex: string;
  max_slippage?: number;
  notes?: string; // Optional user notes
}

enum TradeAction {
  SWAP = "swap",
  ADD_LIQUIDITY = "add_liquidity",
  REMOVE_LIQUIDITY = "remove_liquidity"
}
```

**Example**:
```json
{
  "action": "swap",
  "from_token": "USDC",
  "to_token": "EGLD",
  "amount": 100,
  "dex": "xExchange",
  "max_slippage": 0.02,
  "notes": "Demo trade for testing"
}
```

### Step 2: Pre-Flight Validation

Immediate client-side and server-side checks before confirmation dialog.

**Validation Checks**:

1. **User Permissions**:
```python
async def validate_user_permissions(
    user_id: str,
    trade_input: ForceTradeInput
) -> ValidationResult:
    """Validate user has permission to execute force trade"""

    permissions = await get_user_permissions(user_id)

    # Check if force trades are allowed
    if not permissions.get("allow_force_trades", False):
        return ValidationResult(
            valid=False,
            error="Force trades not enabled for this account"
        )

    # Check trading method is allowed
    allowed_methods = permissions.get("trading_methods", [])
    if trade_input.action not in allowed_methods:
        return ValidationResult(
            valid=False,
            error=f"Trading method '{trade_input.action}' not allowed"
        )

    return ValidationResult(valid=True)
```

2. **Amount Limits**:
```python
async def validate_amount_limits(
    user_id: str,
    trade_input: ForceTradeInput
) -> ValidationResult:
    """Validate trade amount against limits"""

    permissions = await get_user_permissions(user_id)
    max_trade_size = permissions.get("max_trade_size", 5000)

    if trade_input.amount > max_trade_size:
        return ValidationResult(
            valid=False,
            error=f"Amount ${trade_input.amount} exceeds maximum ${max_trade_size}"
        )

    # Check daily volume limit
    daily_volume = await get_daily_trading_volume(user_id)
    max_daily_volume = permissions.get("max_daily_volume", 20000)

    if daily_volume + trade_input.amount > max_daily_volume:
        return ValidationResult(
            valid=False,
            error=f"Trade would exceed daily volume limit (${daily_volume + trade_input.amount} > ${max_daily_volume})"
        )

    return ValidationResult(valid=True)
```

3. **Balance Check**:
```python
async def validate_balance(
    user_id: str,
    trade_input: ForceTradeInput
) -> ValidationResult:
    """Validate user has sufficient balance"""

    wallet_address = await get_user_wallet(user_id)
    balance = await get_token_balance(wallet_address, trade_input.from_token)

    if balance < trade_input.amount:
        return ValidationResult(
            valid=False,
            error=f"Insufficient balance. Have: {balance}, Need: {trade_input.amount}"
        )

    return ValidationResult(valid=True)
```

4. **Market Liquidity Check**:
```python
async def validate_market_liquidity(
    trade_input: ForceTradeInput
) -> ValidationResult:
    """Validate sufficient market liquidity exists"""

    pair_data = await get_pair_data(
        trade_input.from_token,
        trade_input.to_token,
        trade_input.dex
    )

    if not pair_data:
        return ValidationResult(
            valid=False,
            error=f"Trading pair not found on {trade_input.dex}"
        )

    # Estimate price impact
    estimated_impact = await estimate_price_impact(
        pair_data,
        trade_input.amount
    )

    max_slippage = trade_input.max_slippage or 0.02
    if estimated_impact > max_slippage:
        return ValidationResult(
            valid=False,
            error=f"Price impact ({estimated_impact:.2%}) exceeds max slippage ({max_slippage:.2%})"
        )

    return ValidationResult(valid=True)
```

5. **Rate Limiting**:
```python
async def validate_rate_limit(user_id: str) -> ValidationResult:
    """Check rate limiting for force trades"""

    recent_trades = await get_recent_force_trades(
        user_id,
        minutes=5
    )

    MAX_TRADES_PER_5_MIN = 5

    if len(recent_trades) >= MAX_TRADES_PER_5_MIN:
        return ValidationResult(
            valid=False,
            error=f"Rate limit exceeded. Max {MAX_TRADES_PER_5_MIN} trades per 5 minutes"
        )

    return ValidationResult(valid=True)
```

**Complete Pre-Flight Validation**:
```python
async def validate_force_trade(
    user_id: str,
    trade_input: ForceTradeInput
) -> ValidationResult:
    """Run all pre-flight validations"""

    validations = [
        validate_user_permissions(user_id, trade_input),
        validate_amount_limits(user_id, trade_input),
        validate_balance(user_id, trade_input),
        validate_market_liquidity(trade_input),
        validate_rate_limit(user_id)
    ]

    results = await asyncio.gather(*validations)

    # Check if any validation failed
    for result in results:
        if not result.valid:
            return result

    return ValidationResult(valid=True)
```

### Step 3: Confirmation Dialog

Show user estimated trade details and require explicit confirmation.

**Confirmation Data**:
```typescript
interface TradeConfirmation {
  trade_input: ForceTradeInput;
  estimated_output: number;
  estimated_price: number;
  price_impact: number;
  estimated_gas: number;
  total_cost: number;
  warnings: string[];
  requires_2fa?: boolean;
}
```

**Example Confirmation Dialog**:
```
┌─────────────────────────────────────────────┐
│        Confirm Force Trade                  │
├─────────────────────────────────────────────┤
│                                             │
│ Action: Swap                                │
│ From: 100 USDC                              │
│ To: ~2.21 EGLD                              │
│                                             │
│ DEX: xExchange                              │
│ Estimated Price: 45.23 USDC/EGLD            │
│ Price Impact: 0.8%                          │
│ Max Slippage: 2.0%                          │
│ Estimated Gas: 0.001 EGLD (~$0.05)          │
│                                             │
│ ⚠️  Warnings:                               │
│   - This is a manual trade (bypasses AI)   │
│   - Transaction is irreversible            │
│                                             │
│ [Cancel]              [Confirm Trade]       │
└─────────────────────────────────────────────┘
```

**WebSocket Confirmation Flow**:
```python
async def request_trade_confirmation(
    user_id: str,
    trade_input: ForceTradeInput,
    estimated_details: dict
) -> bool:
    """Send confirmation request to user via WebSocket"""

    confirmation_id = generate_confirmation_id()

    # Send confirmation request
    await websocket_manager.broadcast_to_user(
        user_id,
        {
            "type": "force_trade_confirmation_required",
            "confirmation_id": confirmation_id,
            "trade_input": trade_input,
            "estimated_details": estimated_details,
            "expires_at": (datetime.utcnow() + timedelta(minutes=2)).isoformat()
        }
    )

    # Wait for user response (with timeout)
    try:
        response = await wait_for_confirmation(
            confirmation_id,
            timeout=120  # 2 minutes
        )
        return response.get("confirmed", False)
    except TimeoutError:
        return False
```

### Step 4: Create Approved Trade

If user confirms, create a synthetic "approved trade" that can be injected into the agent workflow.

```python
async def create_approved_force_trade(
    user_id: str,
    trade_input: ForceTradeInput
) -> dict:
    """Create approved trade for injection into workflow"""

    trade_id = f"force_trade_{generate_id()}"

    approved_trade = {
        "trade_id": trade_id,
        "source": "force_trade",
        "user_id": user_id,
        "action": trade_input.action,
        "from_token": trade_input.from_token,
        "to_token": trade_input.to_token,
        "amount": trade_input.amount,
        "dex": trade_input.dex,
        "max_slippage": trade_input.max_slippage or 0.02,
        "approved": True,
        "approved_by": "user",
        "risk_score": 0.5,  # Medium risk for manual trades
        "rationale": f"Manual trade requested by user: {trade_input.notes or 'No notes'}",
        "created_at": datetime.utcnow().isoformat(),
        "status": "pending_execution"
    }

    # Store in database
    await db.store_force_trade(approved_trade)

    # Emit event
    await event_bus.publish(
        "force_trade_created",
        approved_trade,
        user_id
    )

    return approved_trade
```

### Step 5: Inject into Agent Workflow

Inject the approved trade into the LangGraph state so it flows through risk and execution agents.

**Option A: Direct Injection (Bypass Risk Agent)**:
```python
async def execute_force_trade_direct(
    user_id: str,
    approved_trade: dict
):
    """Execute force trade directly (bypass risk agent)"""

    # Create agent state
    state = await create_agent_state(user_id)

    # Add approved trade directly
    state["approved_trades"] = [approved_trade]

    # Execute only execution agent
    from src.agents.execution import execution_agent
    result_state = await execution_agent.execute(state)

    return result_state
```

**Option B: Through Risk Agent (Recommended)**:
```python
async def execute_force_trade_with_risk_check(
    user_id: str,
    approved_trade: dict
):
    """Execute force trade through risk agent for additional validation"""

    # Create agent state
    state = await create_agent_state(user_id)

    # Add as proposed trade (will go through risk agent)
    state["proposed_trades"] = [approved_trade]

    # Mark as force trade (risk agent treats differently)
    state["force_trade_mode"] = True

    # Execute risk -> execution workflow
    from src.agents.risk_management import risk_management_agent
    from src.agents.execution import execution_agent

    # Risk validation
    state = await risk_management_agent.validate(state)

    # Check if approved
    if not state["approved_trades"]:
        return {
            "success": False,
            "error": "Risk agent rejected force trade",
            "rejections": state["rejected_trades"]
        }

    # Execute
    state = await execution_agent.execute(state)

    return {
        "success": True,
        "executed_trades": state["executed_trades"],
        "failed_trades": state["failed_trades"]
    }
```

### Step 6: Risk Agent Validation (Optional)

Risk agent can apply additional checks even for force trades.

```python
class RiskManagementAgent:

    async def validate(self, state: AgentState) -> AgentState:
        """Validate trades (including force trades)"""

        proposed_trades = state.get("proposed_trades", [])
        is_force_trade = state.get("force_trade_mode", False)

        for trade in proposed_trades:
            # Apply lighter validation for force trades
            if is_force_trade or trade.get("source") == "force_trade":
                # Skip some checks, but still validate critical safety
                validation_result = await self._validate_force_trade(
                    trade,
                    state
                )
            else:
                # Full validation for automated trades
                validation_result = await self._validate_automated_trade(
                    trade,
                    state
                )

            if validation_result.approved:
                state["approved_trades"].append(trade)
            else:
                state["rejected_trades"].append({
                    **trade,
                    "rejection_reason": validation_result.reason
                })

        return state

    async def _validate_force_trade(
        self,
        trade: dict,
        state: AgentState
    ) -> ValidationResult:
        """Lighter validation for force trades"""

        # Still check absolute safety limits
        if trade["amount"] > 10000:  # Hard limit
            return ValidationResult(
                approved=False,
                reason="Amount exceeds absolute safety limit"
            )

        # Check for obvious manipulation
        if await self._detect_price_manipulation(trade):
            return ValidationResult(
                approved=False,
                reason="Potential price manipulation detected"
            )

        # Approve with warning
        return ValidationResult(
            approved=True,
            risk_score=0.6,  # Higher risk for manual trades
            warnings=["Manual trade - user responsibility"]
        )
```

### Step 7: Execution

Execute trade on blockchain via execution agent.

```python
class ExecutionAgent:

    async def execute(self, state: AgentState) -> AgentState:
        """Execute approved trades"""

        approved_trades = state.get("approved_trades", [])

        for trade in approved_trades:
            try:
                # Emit execution start event
                await self._emit_execution_event(
                    trade["trade_id"],
                    "submitted",
                    "Broadcasting transaction to blockchain",
                    state["user_id"]
                )

                # Build and sign transaction
                tx = await self._build_transaction(trade, state)
                signed_tx = await self._sign_transaction(tx, state)

                # Submit to blockchain
                tx_hash = await self._submit_transaction(signed_tx)

                # Monitor confirmation
                result = await self._monitor_transaction(
                    tx_hash,
                    timeout=60
                )

                if result.success:
                    state["executed_trades"].append({
                        **trade,
                        "tx_hash": tx_hash,
                        "status": "success",
                        "executed_at": datetime.utcnow().isoformat(),
                        "actual_output": result.output,
                        "gas_used": result.gas_used
                    })

                    # Emit success event
                    await self._emit_execution_event(
                        trade["trade_id"],
                        "success",
                        f"Trade executed successfully. TX: {tx_hash}",
                        state["user_id"],
                        blockchain_data={
                            "tx_hash": tx_hash,
                            "block_height": result.block_height,
                            "gas_used": result.gas_used
                        }
                    )
                else:
                    state["failed_trades"].append({
                        **trade,
                        "status": "failed",
                        "error": result.error,
                        "tx_hash": tx_hash
                    })

                    # Emit failure event
                    await self._emit_execution_event(
                        trade["trade_id"],
                        "failed",
                        f"Trade execution failed: {result.error}",
                        state["user_id"]
                    )

            except Exception as e:
                logger.error("Trade execution error", trade_id=trade["trade_id"], error=str(e))
                state["failed_trades"].append({
                    **trade,
                    "status": "failed",
                    "error": str(e)
                })

        return state
```

### Step 8: Real-time Feedback

Send real-time updates to user via WebSocket throughout execution.

**Events Emitted**:

1. **Trade Submitted**:
```json
{
  "type": "trade_execution",
  "trade_id": "force_trade_xyz123",
  "status": "submitted",
  "stage": "broadcasting",
  "message": "Broadcasting transaction to blockchain..."
}
```

2. **Transaction Pending**:
```json
{
  "type": "trade_execution",
  "trade_id": "force_trade_xyz123",
  "status": "pending",
  "stage": "confirming",
  "tx_hash": "0xabc123...",
  "message": "Transaction submitted. Waiting for confirmation..."
}
```

3. **Trade Completed**:
```json
{
  "type": "trade_execution",
  "trade_id": "force_trade_xyz123",
  "status": "success",
  "stage": "confirmed",
  "tx_hash": "0xabc123...",
  "message": "Trade executed successfully!",
  "result": {
    "from_token": "USDC",
    "from_amount": 100,
    "to_token": "EGLD",
    "to_amount": 2.19,
    "slippage": 0.009,
    "gas_used": 15000000
  },
  "blockchain": {
    "tx_hash": "0xabc123...",
    "block_height": 12345678,
    "explorer_url": "https://explorer.multiversx.com/transactions/0xabc123..."
  }
}
```

4. **Trade Failed**:
```json
{
  "type": "trade_execution",
  "trade_id": "force_trade_xyz123",
  "status": "failed",
  "stage": "failed",
  "error": "Insufficient liquidity",
  "message": "Trade execution failed: Insufficient liquidity"
}
```

## API Endpoints

### POST /api/v1/force-trade

Initiate force trade.

**Request**:
```json
{
  "action": "swap",
  "from_token": "USDC",
  "to_token": "EGLD",
  "amount": 100,
  "dex": "xExchange",
  "max_slippage": 0.02,
  "notes": "Demo trade"
}
```

**Response** (Success):
```json
{
  "success": true,
  "trade_id": "force_trade_xyz123",
  "status": "pending_confirmation",
  "confirmation_id": "conf_abc456",
  "estimated_output": 2.21,
  "estimated_price": 45.23,
  "price_impact": 0.008,
  "estimated_gas": 0.001,
  "expires_at": "2025-10-19T14:35:00Z"
}
```

**Response** (Validation Error):
```json
{
  "success": false,
  "error": "AMOUNT_EXCEEDS_LIMIT",
  "message": "Amount $10000 exceeds maximum $5000",
  "details": {
    "requested_amount": 10000,
    "max_allowed": 5000
  }
}
```

### POST /api/v1/force-trade/confirm

Confirm force trade after user approval.

**Request**:
```json
{
  "confirmation_id": "conf_abc456",
  "confirmed": true
}
```

**Response**:
```json
{
  "success": true,
  "trade_id": "force_trade_xyz123",
  "status": "executing",
  "message": "Trade confirmed and submitted for execution"
}
```

### GET /api/v1/force-trade/{trade_id}/status

Get force trade status.

**Response**:
```json
{
  "trade_id": "force_trade_xyz123",
  "status": "success",
  "created_at": "2025-10-19T14:30:00Z",
  "executed_at": "2025-10-19T14:30:15Z",
  "trade_details": {
    "action": "swap",
    "from_token": "USDC",
    "from_amount": 100,
    "to_token": "EGLD",
    "to_amount": 2.19,
    "slippage": 0.009
  },
  "blockchain": {
    "tx_hash": "0xabc123...",
    "block_height": 12345678,
    "gas_used": 15000000
  }
}
```

## Frontend Implementation

### Force Trade Panel Component

```typescript
import React, { useState } from 'react';
import { useWebSocket } from './hooks/useWebSocket';

interface ForceTradeFormData {
  action: string;
  from_token: string;
  to_token: string;
  amount: number;
  dex: string;
  max_slippage: number;
  notes: string;
}

export function ForceTradePanelComponent() {
  const [formData, setFormData] = useState<ForceTradeFormData>({
    action: 'swap',
    from_token: 'USDC',
    to_token: 'EGLD',
    amount: 100,
    dex: 'xExchange',
    max_slippage: 0.02,
    notes: ''
  });

  const [confirmationData, setConfirmationData] = useState<any>(null);
  const [isExecuting, setIsExecuting] = useState(false);

  const { send } = useWebSocket({
    url: 'wss://api.hyperyield.io/ws',
    token: 'user-jwt-token',
    userId: 'user_123',
    onMessage: (event) => {
      if (event.type === 'force_trade_confirmation_required') {
        setConfirmationData(event);
      } else if (event.type === 'trade_execution') {
        // Update execution status
        if (event.status === 'success' || event.status === 'failed') {
          setIsExecuting(false);
        }
      }
    }
  });

  const handleSubmit = async () => {
    try {
      const response = await fetch('/api/v1/force-trade', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      });

      const result = await response.json();

      if (result.success) {
        // Wait for confirmation via WebSocket
        // Confirmation dialog will appear automatically
      } else {
        alert(`Error: ${result.message}`);
      }
    } catch (error) {
      alert(`Error: ${error.message}`);
    }
  };

  const handleConfirm = async () => {
    try {
      const response = await fetch('/api/v1/force-trade/confirm', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          confirmation_id: confirmationData.confirmation_id,
          confirmed: true
        })
      });

      const result = await response.json();

      if (result.success) {
        setIsExecuting(true);
        setConfirmationData(null);
      }
    } catch (error) {
      alert(`Error: ${error.message}`);
    }
  };

  return (
    <div>
      <h2>Force Trade</h2>

      {/* Trade Form */}
      <form onSubmit={(e) => { e.preventDefault(); handleSubmit(); }}>
        {/* Form fields */}
        <button type="submit">Execute Trade</button>
      </form>

      {/* Confirmation Dialog */}
      {confirmationData && (
        <div className="confirmation-modal">
          <h3>Confirm Trade</h3>
          <p>From: {formData.amount} {formData.from_token}</p>
          <p>To: ~{confirmationData.estimated_details.estimated_output} {formData.to_token}</p>
          <button onClick={handleConfirm}>Confirm</button>
          <button onClick={() => setConfirmationData(null)}>Cancel</button>
        </div>
      )}

      {/* Execution Status */}
      {isExecuting && (
        <div>Executing trade...</div>
      )}
    </div>
  );
}
```

## Security Considerations

1. **Authentication**: Verify JWT token for all force trade requests
2. **Authorization**: Check user has `allow_force_trades` permission
3. **Rate Limiting**: Limit force trade frequency per user
4. **Audit Logging**: Log all force trades with user ID, timestamp, and details
5. **2FA**: Require 2FA for large force trades (> $1000)
6. **IP Whitelisting**: Optional IP restriction for force trades
7. **Confirmation Required**: Always require explicit user confirmation

## Testing

```python
import pytest

@pytest.mark.asyncio
async def test_force_trade_validation():
    """Test force trade validation logic"""

    trade_input = ForceTradeInput(
        action="swap",
        from_token="USDC",
        to_token="EGLD",
        amount=100,
        dex="xExchange"
    )

    result = await validate_force_trade("user_123", trade_input)
    assert result.valid is True


@pytest.mark.asyncio
async def test_force_trade_exceeds_limit():
    """Test force trade amount validation"""

    trade_input = ForceTradeInput(
        action="swap",
        from_token="USDC",
        to_token="EGLD",
        amount=10000,  # Exceeds limit
        dex="xExchange"
    )

    result = await validate_force_trade("user_123", trade_input)
    assert result.valid is False
    assert "exceeds maximum" in result.error


@pytest.mark.asyncio
async def test_force_trade_execution():
    """Test force trade execution flow"""

    approved_trade = {
        "trade_id": "force_trade_test",
        "action": "swap",
        "from_token": "USDC",
        "to_token": "EGLD",
        "amount": 100,
        "source": "force_trade"
    }

    result = await execute_force_trade_with_risk_check(
        "user_123",
        approved_trade
    )

    assert result["success"] is True
    assert len(result["executed_trades"]) > 0
```

## Monitoring

Track these metrics:
- Force trade frequency per user
- Force trade success/failure rates
- Average execution time
- Validation rejection reasons
- User confirmation rates

## Documentation for Users

Provide clear documentation explaining:
1. What force trades are for (demo, testing, emergency)
2. Safety checks that are applied
3. How to use the force trade panel
4. Rate limits and restrictions
5. Costs (gas fees, slippage)
