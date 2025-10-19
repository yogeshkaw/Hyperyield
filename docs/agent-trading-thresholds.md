# Agent Trading Thresholds Configuration

## Overview

Added comprehensive trading threshold configuration for AI agents in the Multi-Agent Trading Dashboard. This allows users to set and monitor trading limits, risk parameters, and safety thresholds for automated trading agents.

## Implementation Details

### 1. AgentConfiguration Component
**Location:** `frontend/src/components/agent/AgentConfiguration.tsx`

#### Features:
- **Quick Risk Presets**: Low, Medium, and High risk profiles
- **Trade Size Limits**: Min/Max per trade and daily volume caps
- **Risk Parameters**: Slippage tolerance, stop-loss, and leverage controls
- **Advanced Settings**: Protocol and token whitelisting
- **Visual Risk Indicators**: Color-coded risk level display
- **API Integration**: Saves configuration to backend permissions system

#### Configuration Options:

##### Trade Size Limits
- **Min Trade Size**: Minimum amount per trade (USDC)
- **Max Trade Size**: Maximum amount per trade (USDC)
- **Max Daily Volume**: Total trading volume allowed per day (USDC)

##### Risk Parameters
- **Max Slippage**: Acceptable price slippage (0.1% - 5.0%)
- **Stop Loss**: Automatic loss threshold (1% - 20%)
- **Max Leverage**: Trading leverage multiplier (1x - 5x)

##### Advanced Settings
- **Allowed Protocols**: xexchange, ashswap, onedex
- **Allowed Tokens**: EGLD, USDC, WEGLD, MEX, UTK
- **Allowed Actions**: swap, provide_liquidity, remove_liquidity

#### Risk Presets

```typescript
Low Risk:
  - Max Trade Size: $500
  - Max Slippage: 0.5%
  - Stop Loss: 3.0%
  - Max Daily Volume: $5,000

Medium Risk:
  - Max Trade Size: $2,000
  - Max Slippage: 1.5%
  - Stop Loss: 5.0%
  - Max Daily Volume: $20,000

High Risk:
  - Max Trade Size: $5,000
  - Max Slippage: 3.0%
  - Stop Loss: 10.0%
  - Max Daily Volume: $50,000
```

### 2. ThresholdStatus Component
**Location:** `frontend/src/components/agent/ThresholdStatus.tsx`

#### Features:
- **Real-time Monitoring**: Visual progress bars showing usage vs limits
- **Color-coded Alerts**: Green (safe), Yellow (warning), Red (critical)
- **Threshold Metrics**:
  - Trade Size (current vs limit)
  - Daily Volume (used vs limit)
  - Slippage (average vs tolerance)
  - Stop Loss (triggers vs threshold)
- **Summary Dashboard**: Count of safe, warning, and critical thresholds
- **Automated Warnings**: Alert when approaching 90% of any limit

### 3. Multi-Agent Page Integration
**Location:** `frontend/src/app/dashboard/multi-agent/page.tsx`

Added a new "Configuration" tab to the multi-agent dashboard with:
- Side-by-side layout of configuration and status monitoring
- Real-time threshold status visualization
- Seamless integration with existing agent system

### 4. Backend Integration
**Uses existing API:** `backend/src/api/permissions.py`

The configuration saves to the permission system which includes:
- Verifiable Credentials (W3C standard)
- Database persistence
- User-specific configurations
- Time-based expiration (24 hours default)
- Revocation support

## API Endpoints

### Grant Permission with Thresholds
```http
POST /api/permissions/grant
Content-Type: application/json

{
  "agent_id": "uuid",
  "user_id": "uuid",
  "max_trade_size": 1000,
  "max_daily_volume": 10000,
  "max_slippage": 0.01,
  "stop_loss": 0.05,
  "max_leverage": 1.0,
  "allowed_protocols": ["xexchange", "ashswap"],
  "allowed_tokens": ["EGLD", "USDC"],
  "allowed_actions": ["swap"],
  "duration_hours": 24
}
```

### Get Permissions
```http
GET /api/permissions?user_id=uuid
```

### Revoke Permission
```http
DELETE /api/permissions/{permission_id}/revoke
```

## UI Components Added

### Badge Component
**Location:** `frontend/src/components/ui/badge.tsx`
- Used for displaying protocols, tokens, and status indicators
- Variants: default, secondary, destructive, outline

### Slider Component
**Location:** `frontend/src/components/ui/slider.tsx`
- Interactive sliders for threshold configuration
- Based on Radix UI primitives
- Smooth value adjustments with visual feedback

## Usage Flow

1. **Navigate to Configuration Tab**
   - Open Multi-Agent Dashboard
   - Click "Configuration" tab

2. **Select Risk Profile**
   - Choose from Low, Medium, or High risk presets
   - Or customize individual parameters

3. **Adjust Thresholds**
   - Set trade size limits (min/max)
   - Configure daily volume cap
   - Adjust risk parameters (slippage, stop-loss, leverage)

4. **Configure Advanced Settings** (Optional)
   - Enable/disable specific protocols
   - Whitelist trading tokens
   - Review action permissions

5. **Save Configuration**
   - Click "Save Configuration"
   - System creates permission entry
   - Configuration activates for all agents

6. **Monitor Thresholds**
   - View real-time usage in ThresholdStatus panel
   - Track progress bars for each limit
   - Receive warnings when approaching limits

## Safety Features

### Risk Warnings
- High-risk configurations show prominent warnings
- Color-coded risk level indicators
- Real-time validation of threshold values

### Threshold Enforcement
- Backend validates all trade requests against permissions
- Automatic rejection of trades exceeding limits
- Daily volume tracking and enforcement
- Slippage protection on all trades

### Monitoring & Alerts
- Real-time threshold status visualization
- 90% limit warning system
- Critical threshold indicators
- Safe/Warning/Critical categorization

## Database Schema

The configuration is stored in the `permissions` table:

```sql
- id: UUID (primary key)
- user_id: UUID (foreign key)
- agent_id: UUID
- credential_id: String (verifiable credential ID)
- max_trade_size: Decimal
- max_daily_volume: Decimal
- max_slippage: Decimal
- stop_loss: Decimal
- max_leverage: Decimal
- allowed_protocols: String[]
- allowed_actions: String[]
- allowed_tokens: String[]
- daily_volume_used: Decimal (tracked)
- granted_at: Timestamp
- expires_at: Timestamp
- revoked: Boolean
- blockchain_tx: String (optional)
```

## Security Considerations

1. **Verifiable Credentials**: Uses W3C VC standard for permission attestation
2. **Time-bound Permissions**: Default 24-hour expiration
3. **Revocation Support**: Instant permission revocation capability
4. **User-specific**: Permissions tied to specific user IDs
5. **Daily Limits**: Volume tracking prevents excessive trading
6. **Protocol Whitelisting**: Restricts agents to approved DEXes
7. **Token Whitelisting**: Limits trading to approved tokens

## Testing

### Manual Testing Scenarios

1. **Risk Profile Switching**
   - Switch between Low/Medium/High presets
   - Verify threshold values update correctly
   - Check risk level indicator changes

2. **Threshold Limits**
   - Set low daily volume limit (e.g., $1000)
   - Attempt trades exceeding limit
   - Verify rejection with appropriate error

3. **Slippage Protection**
   - Set max slippage to 0.5%
   - Test trades with high price impact
   - Confirm trades rejected when slippage exceeds limit

4. **Visual Monitoring**
   - Execute trades and watch progress bars update
   - Verify color changes at 50%, 80%, 90% thresholds
   - Check warning messages appear appropriately

## Future Enhancements

1. **Real-time Updates**: WebSocket integration for live threshold updates
2. **Historical Analytics**: Track threshold usage over time
3. **Notifications**: Push notifications when approaching limits
4. **Multi-agent Profiles**: Different thresholds per agent type
5. **Dynamic Adjustment**: Auto-adjust thresholds based on market conditions
6. **Portfolio-level Limits**: Aggregate limits across all agents
7. **Risk Scoring**: Calculate and display overall portfolio risk score

## Dependencies Added

```json
{
  "@radix-ui/react-slider": "^1.2.1",
  "class-variance-authority": "^0.7.1"
}
```

## Files Modified

- `frontend/src/app/dashboard/multi-agent/page.tsx`
- `backend/src/api/permissions.py` (existing, no changes needed)

## Files Created

- `frontend/src/components/agent/AgentConfiguration.tsx`
- `frontend/src/components/agent/ThresholdStatus.tsx`
- `frontend/src/components/ui/badge.tsx`
- `frontend/src/components/ui/slider.tsx`
- `docs/agent-trading-thresholds.md` (this file)

## Conclusion

The trading threshold configuration system provides comprehensive risk management for AI trading agents. Users can confidently delegate trading authority while maintaining strict controls over trade sizes, risk exposure, and asset selection. The visual monitoring system ensures transparency and allows for proactive threshold management.
