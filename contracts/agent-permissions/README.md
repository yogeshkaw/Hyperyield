# Agent Permissions Smart Contract

MultiversX blockchain smart contract for managing AI agent permissions with verifiable credentials in the HyperYield platform.

## Features

### ✅ Permission Management
- **Grant Permission**: Create time-limited permissions with W3C Verifiable Credentials
- **Revoke Permission**: Instantly revoke agent access
- **Validate Permission**: Real-time validation with financial limits
- **Query Permissions**: Get permissions by user, agent, or ID

### 🔒 Security Features
- **Financial Limits**: Max trade size and daily volume caps
- **Risk Parameters**: Slippage, stop-loss, and leverage controls
- **Time-Bound**: Automatic expiration after duration
- **Instant Revocation**: User can revoke at any time
- **Daily Volume Reset**: Automatic 24-hour volume tracking

### 📊 Audit Trail
- **Permission Granted Event**: Blockchain-recorded permission creation
- **Permission Revoked Event**: Blockchain-recorded revocation
- **Immutable History**: All actions permanently recorded on-chain

## Contract Endpoints

### Write Operations

#### `grantPermission`
Grant permission to an AI agent with financial and risk limits.

**Parameters**:
- `agent_id` - Unique agent identifier
- `credential_id` - W3C Verifiable Credential ID
- `credential_data` - VC JSON data
- `max_trade_size` - Maximum single trade size (in wei)
- `max_daily_volume` - Maximum 24h trading volume (in wei)
- `max_slippage` - Max slippage in basis points (100 = 1%)
- `stop_loss` - Stop loss in basis points (500 = 5%)
- `max_leverage` - Max leverage * 100 (100 = 1x, 150 = 1.5x)
- `duration_seconds` - Permission validity duration

**Returns**: `u64` - Permission ID

**Example**:
```bash
grant_permission(
  "agent_550e8400",
  "vc:hyperyield:abc123",
  "{}",
  100000000000000000000,  # 100 EGLD
  5000000000000000000000, # 5000 EGLD
  100,  # 1% slippage
  500,  # 5% stop loss
  100,  # 1x leverage
  86400 # 24 hours
)
```

#### `revokePermission`
Revoke an existing permission.

**Parameters**:
- `permission_id` - ID of permission to revoke

**Errors**:
- Permission does not exist
- Only owner can revoke
- Already revoked

#### `validatePermission`
Validate permission and track volume usage.

**Parameters**:
- `permission_id` - Permission to validate
- `trade_amount` - Trade size in wei

**Returns**: `bool` - Valid or not

**Validation Checks**:
1. Permission exists
2. Not revoked
3. Not expired
4. Trade size within limit
5. Daily volume within limit (auto-resets after 24h)

### Read Operations

#### `getPermission`
Get permission details by ID.

**Returns**:
```rust
Permission {
  id: u64,
  user_address: Address,
  agent_id: String,
  credential_id: String,
  credential_data: String,
  max_trade_size: BigUint,
  max_daily_volume: BigUint,
  max_slippage: u64,
  stop_loss: u64,
  max_leverage: u64,
  granted_at: u64,
  expires_at: u64,
  revoked: bool,
  revoked_at: u64,
  daily_volume_used: BigUint,
  last_volume_reset: u64
}
```

#### `getUserPermissions`
Get all permission IDs for a user address.

#### `getAgentPermissions`
Get all permission IDs for an agent.

#### `getTotalPermissions`
Get total number of permissions created.

## Events

### `permissionGranted`
Emitted when a new permission is created.

**Indexed Fields**:
- `permission_id`
- `user_address`
- `agent_id`

**Fields**:
- `credential_id`
- `granted_at`
- `expires_at`

### `permissionRevoked`
Emitted when a permission is revoked.

**Indexed Fields**:
- `permission_id`
- `agent_id`

**Fields**:
- `revoked_at`

## Building the Contract

### Prerequisites
```bash
# Install Rust
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# Install MultiversX SDK (requires compatible Rust nightly)
cargo install multiversx-sc-meta

# Add WASM target
rustup target add wasm32-unknown-unknown
```

### Build
```bash
cd contracts/agent-permissions
sc-meta all build --locked
```

Output will be in `output/agent-permissions.wasm`

## Deployment

### Devnet Deployment

1. **Set up wallet**:
```bash
export WALLET_PEM="~/multiversx-sdk/testwallets/latest/users/alice.pem"
```

2. **Deploy**:
```bash
cd interaction
./devnet.snippets.sh deploy
```

3. **Get contract address**:
```bash
cat devnet-deploy.interaction.json | grep "contractAddress"
```

### Interaction Examples

**Grant permission**:
```bash
export CONTRACT_ADDRESS="erd1qqqqqqqqqqqqqpgq..."
./devnet.snippets.sh grant_permission
```

**Get permission**:
```bash
./devnet.snippets.sh get_permission 1
```

**Revoke permission**:
```bash
./devnet.snippets.sh revoke_permission 1
```

**Validate permission**:
```bash
./devnet.snippets.sh validate_permission 1 50000000000000000000
```

## Testing

Run integration tests:
```bash
cargo test
```

## Security Considerations

### On-Chain Validation
- ✅ Permission existence
- ✅ Expiration timestamps
- ✅ Revocation status
- ✅ Financial limits
- ✅ Daily volume tracking

### User Protection
- ✅ Only permission owner can revoke
- ✅ Time-limited permissions (no perpetual access)
- ✅ Granular financial controls
- ✅ Real-time volume tracking
- ✅ Immutable audit trail

### Best Practices
1. **Short Duration**: Grant permissions for hours/days, not months
2. **Conservative Limits**: Start with low trade sizes
3. **Monitor Volume**: Check daily volume usage
4. **Revoke Quickly**: Revoke immediately if suspicious activity
5. **Audit Trail**: Review blockchain events regularly

## Integration with HyperYield Backend

The backend integrates with this contract via:

1. **Permission Grant**: Backend calls `grantPermission` after Civic verification
2. **Pre-Trade Validation**: Backend queries `validatePermission` before each trade
3. **Revocation**: Backend calls `revokePermission` on user request
4. **Audit**: Backend monitors blockchain events for compliance

See [backend integration guide](../../backend/docs/SMART_CONTRACT_INTEGRATION.md) for details.

## Gas Costs

Estimated gas costs on MultiversX devnet:

- Deploy: ~60M gas
- Grant Permission: ~10M gas
- Revoke Permission: ~5M gas
- Validate Permission: ~3M gas (state update)
- Query (view): Free

## Mainnet Deployment

⚠️ **Before mainnet deployment**:

1. Complete security audit
2. Test thoroughly on devnet
3. Conduct load testing
4. Review all error cases
5. Set up monitoring
6. Prepare upgrade path

## License

Proprietary - HyperYield Team

---

**Contract Status**: ✅ Code Complete, Ready for SDK Setup
**Deployment Status**: ⏳ Awaiting MultiversX SDK compatibility
**Integration**: Ready for backend connection
