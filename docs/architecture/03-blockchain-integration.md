# HyperYield - MultiversX Blockchain Integration

## Overview

HyperYield leverages MultiversX's unique features for high-frequency DeFi operations:
- 6-second finality
- $0.001 transaction fees
- 30 shards for parallel execution
- ESDT token standard

## MultiversX Architecture

### Network Structure

```
MultiversX Network
├─ Metachain (Shard 4294967295)
│  └─ Coordinates all shards
├─ Shard 0 (First execution shard)
├─ Shard 1 (Second execution shard)
├─ Shard 2 (Third execution shard)
└─ ... (up to 30 shards)

Each shard processes ~15,000 TPS
Total network capacity: ~450,000 TPS
```

### Account Model

```python
{
    "address": "erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th",
    "nonce": 42,  # Transaction counter
    "balance": "1000000000000000000",  # EGLD in wei (1 EGLD)
    "shard": 0,  # Account's home shard
    "tokens": {
        "MEX-455c57": "5000000000000000000",  # 5 MEX
        "USDC-c76f1f": "10000000000"  # 10 USDC (6 decimals)
    }
}
```

## Smart Contract Integration

### Agent Authorization Contract

**Purpose**: Store and verify agent permissions on-chain for audit trail.

**Contract Functions**:

```rust
#![no_std]

use multiversx_sc::imports::*;

#[multiversx_sc::contract]
pub trait AgentAuthorizationContract {
    #[init]
    fn init(&self) {}

    // Grant agent permissions
    #[endpoint(grantPermissions)]
    fn grant_permissions(
        &self,
        agent_address: ManagedAddress,
        max_trade_size: BigUint,
        max_daily_volume: BigUint,
        allowed_tokens: MultiValueEncoded<TokenIdentifier>,
        valid_until: u64  // Unix timestamp
    ) {
        let caller = self.blockchain().get_caller();

        let permission = Permission {
            user: caller.clone(),
            agent: agent_address.clone(),
            max_trade_size,
            max_daily_volume,
            allowed_tokens: allowed_tokens.to_vec(),
            valid_until,
            daily_volume_used: BigUint::zero(),
            last_reset: self.blockchain().get_block_timestamp(),
            revoked: false
        };

        self.permissions(&caller, &agent_address).set(permission);

        self.permission_granted_event(&caller, &agent_address, valid_until);
    }

    // Revoke agent permissions
    #[endpoint(revokePermissions)]
    fn revoke_permissions(&self, agent_address: ManagedAddress) {
        let caller = self.blockchain().get_caller();

        self.permissions(&caller, &agent_address).update(|p| {
            p.revoked = true;
        });

        self.permission_revoked_event(&caller, &agent_address);
    }

    // Validate agent action
    #[endpoint(validateAction)]
    fn validate_action(
        &self,
        user_address: ManagedAddress,
        agent_address: ManagedAddress,
        trade_size: BigUint,
        token: TokenIdentifier
    ) -> bool {
        let permission = self.permissions(&user_address, &agent_address).get();

        // Check if not revoked
        require!(!permission.revoked, "Permission revoked");

        // Check expiration
        let current_time = self.blockchain().get_block_timestamp();
        require!(current_time < permission.valid_until, "Permission expired");

        // Check trade size
        require!(trade_size <= permission.max_trade_size, "Trade size exceeds limit");

        // Check token allowed
        require!(permission.allowed_tokens.contains(&token), "Token not allowed");

        // Check daily volume (reset if new day)
        let mut perm = permission.clone();
        if self.is_new_day(perm.last_reset) {
            perm.daily_volume_used = BigUint::zero();
            perm.last_reset = current_time;
        }

        let new_daily_volume = &perm.daily_volume_used + &trade_size;
        require!(new_daily_volume <= perm.max_daily_volume, "Daily volume exceeded");

        perm.daily_volume_used = new_daily_volume;
        self.permissions(&user_address, &agent_address).set(perm);

        true
    }

    // Record executed trade for audit trail
    #[endpoint(recordTrade)]
    fn record_trade(
        &self,
        user_address: ManagedAddress,
        trade_type: ManagedBuffer,  // "swap", "liquidity", "stake"
        token_in: TokenIdentifier,
        amount_in: BigUint,
        token_out: TokenIdentifier,
        amount_out: BigUint,
        dex: ManagedBuffer
    ) {
        let caller = self.blockchain().get_caller();

        let trade = Trade {
            user: user_address.clone(),
            agent: caller,
            trade_type,
            token_in,
            amount_in,
            token_out,
            amount_out,
            dex,
            timestamp: self.blockchain().get_block_timestamp(),
            block_nonce: self.blockchain().get_block_nonce()
        };

        self.trades(&user_address).push(&trade);

        self.trade_executed_event(&user_address, &trade);
    }

    // Helper function
    fn is_new_day(&self, last_reset: u64) -> bool {
        let current_time = self.blockchain().get_block_timestamp();
        current_time - last_reset >= 86400  // 24 hours
    }

    // Storage
    #[storage_mapper("permissions")]
    fn permissions(
        &self,
        user: &ManagedAddress,
        agent: &ManagedAddress
    ) -> SingleValueMapper<Permission<Self::Api>>;

    #[storage_mapper("trades")]
    fn trades(&self, user: &ManagedAddress) -> VecMapper<Trade<Self::Api>>;

    // Events
    #[event("permissionGranted")]
    fn permission_granted_event(
        &self,
        #[indexed] user: &ManagedAddress,
        #[indexed] agent: &ManagedAddress,
        valid_until: u64
    );

    #[event("permissionRevoked")]
    fn permission_revoked_event(
        &self,
        #[indexed] user: &ManagedAddress,
        #[indexed] agent: &ManagedAddress
    );

    #[event("tradeExecuted")]
    fn trade_executed_event(
        &self,
        #[indexed] user: &ManagedAddress,
        trade: &Trade<Self::Api>
    );
}

#[derive(TypeAbi, TopEncode, TopDecode, NestedEncode, NestedDecode, Clone)]
pub struct Permission<M: ManagedTypeApi> {
    user: ManagedAddress<M>,
    agent: ManagedAddress<M>,
    max_trade_size: BigUint<M>,
    max_daily_volume: BigUint<M>,
    allowed_tokens: ManagedVec<M, TokenIdentifier<M>>,
    valid_until: u64,
    daily_volume_used: BigUint<M>,
    last_reset: u64,
    revoked: bool
}

#[derive(TypeAbi, TopEncode, TopDecode, NestedEncode, NestedDecode)]
pub struct Trade<M: ManagedTypeApi> {
    user: ManagedAddress<M>,
    agent: ManagedAddress<M>,
    trade_type: ManagedBuffer<M>,
    token_in: TokenIdentifier<M>,
    amount_in: BigUint<M>,
    token_out: TokenIdentifier<M>,
    amount_out: BigUint<M>,
    dex: ManagedBuffer<M>,
    timestamp: u64,
    block_nonce: u64
}
```

## DEX Integration

### xExchange (Primary DEX)

**Router Contract**: `erd1qqqqqqqqqqqqqpgqq66xk9gfr4esuhem3jru86wg5hvp33a62jps2fy57p`

**Key Functions**:

```python
from multiversx_sdk import ProxyNetworkProvider, Transaction, Address

# Swap tokens
def swap_tokens_fixed_input(
    user_address: str,
    token_in: str,
    amount_in: int,
    token_out: str,
    amount_out_min: int
):
    """
    Swap exact input amount for minimum output amount
    """
    router = "erd1qqqqqqqqqqqqqpgqq66xk9gfr4esuhem3jru86wg5hvp33a62jps2fy57p"

    tx = Transaction(
        sender=Address.from_bech32(user_address),
        receiver=Address.from_bech32(router),
        gas_limit=10_000_000,
        data=f"ESDTTransfer@{token_in}@{hex(amount_in)[2:]}@swapTokensFixedInput@{token_out}@{hex(amount_out_min)[2:]}"
    )

    return tx

# Add liquidity
def add_liquidity(
    user_address: str,
    token_a: str,
    amount_a: int,
    token_b: str,
    amount_b: int,
    amount_a_min: int,
    amount_b_min: int
):
    """
    Add liquidity to a pool
    """
    router = "erd1qqqqqqqqqqqqqpgqq66xk9gfr4esuhem3jru86wg5hvp33a62jps2fy57p"

    # Multi-ESDT transfer for both tokens
    tx = Transaction(
        sender=Address.from_bech32(user_address),
        receiver=Address.from_bech32(router),
        gas_limit=15_000_000,
        data=f"MultiESDTNFTTransfer@{router[4:]}@02@{token_a}@00@{hex(amount_a)[2:]}@{token_b}@00@{hex(amount_b)[2:]}@addLiquidity@{hex(amount_a_min)[2:]}@{hex(amount_b_min)[2:]}"
    )

    return tx

# Remove liquidity
def remove_liquidity(
    user_address: str,
    lp_token: str,
    lp_amount: int,
    token_a_min: int,
    token_b_min: int
):
    """
    Remove liquidity from a pool
    """
    router = "erd1qqqqqqqqqqqqqpgqq66xk9gfr4esuhem3jru86wg5hvp33a62jps2fy57p"

    tx = Transaction(
        sender=Address.from_bech32(user_address),
        receiver=Address.from_bech32(router),
        gas_limit=12_000_000,
        data=f"ESDTTransfer@{lp_token}@{hex(lp_amount)[2:]}@removeLiquidity@{hex(token_a_min)[2:]}@{hex(token_b_min)[2:]}"
    )

    return tx
```

### JewelSwap (Yield Farming)

**Farm Contracts**: Various (per pool)

**Staking Flow**:

```python
def stake_in_farm(
    user_address: str,
    farm_address: str,
    lp_token: str,
    lp_amount: int
):
    """
    Stake LP tokens in farm to earn rewards
    """
    tx = Transaction(
        sender=Address.from_bech32(user_address),
        receiver=Address.from_bech32(farm_address),
        gas_limit=8_000_000,
        data=f"ESDTTransfer@{lp_token}@{hex(lp_amount)[2:]}@enterFarm"
    )

    return tx

def claim_rewards(
    user_address: str,
    farm_address: str
):
    """
    Claim accumulated farm rewards
    """
    tx = Transaction(
        sender=Address.from_bech32(user_address),
        receiver=Address.from_bech32(farm_address),
        gas_limit=6_000_000,
        data="claimRewards"
    )

    return tx

def compound_rewards(
    user_address: str,
    farm_address: str
):
    """
    Auto-compound rewards back into farm
    """
    tx = Transaction(
        sender=Address.from_bech32(user_address),
        receiver=Address.from_bech32(farm_address),
        gas_limit=10_000_000,
        data="compoundRewards"
    )

    return tx
```

## Cross-Shard Operations

### Price Arbitrage Detection

```python
async def detect_cross_shard_arbitrage(token_pair: str):
    """
    Monitor same token pair across shards for price differences
    """
    shards = [0, 1, 2]
    prices = {}

    # Fetch prices from each shard concurrently
    tasks = []
    for shard in shards:
        tasks.append(get_price_on_shard(token_pair, shard))

    results = await asyncio.gather(*tasks)

    for shard, price in zip(shards, results):
        prices[shard] = price

    # Find arbitrage opportunities
    opportunities = []
    for buy_shard, buy_price in prices.items():
        for sell_shard, sell_price in prices.items():
            if buy_shard != sell_shard:
                profit_pct = (sell_price - buy_price) / buy_price

                # Account for fees (0.3% per swap + cross-shard tx fee)
                net_profit_pct = profit_pct - 0.006 - 0.0001

                if net_profit_pct > 0.01:  # 1% minimum profit
                    opportunities.append({
                        "token_pair": token_pair,
                        "buy_shard": buy_shard,
                        "buy_price": buy_price,
                        "sell_shard": sell_shard,
                        "sell_price": sell_price,
                        "profit_pct": net_profit_pct * 100,
                        "execution_time_estimate": 12  # 2 blocks
                    })

    return opportunities
```

### Cross-Shard Transaction Execution

```python
async def execute_cross_shard_arbitrage(
    user_address: str,
    token_pair: str,
    amount: int,
    buy_shard: int,
    sell_shard: int
):
    """
    Execute arbitrage across shards

    Flow:
    1. Buy on buy_shard
    2. Wait for confirmation
    3. Sell on sell_shard
    """
    proxy = ProxyNetworkProvider("https://devnet-gateway.multiversx.com")

    # Step 1: Buy on buy_shard
    buy_dex = get_dex_on_shard(buy_shard)
    buy_tx = swap_tokens_fixed_input(
        user_address,
        "USDC-c76f1f",
        amount,
        token_pair,
        0  # Will calculate min based on slippage
    )

    buy_tx_hash = await proxy.send_transaction(buy_tx)
    print(f"Buy transaction: {buy_tx_hash}")

    # Wait for confirmation (6 seconds avg)
    await wait_for_confirmation(buy_tx_hash)

    # Get actual output amount
    buy_result = await proxy.get_transaction(buy_tx_hash)
    tokens_received = parse_output_amount(buy_result)

    # Step 2: Sell on sell_shard
    sell_dex = get_dex_on_shard(sell_shard)
    sell_tx = swap_tokens_fixed_input(
        user_address,
        token_pair,
        tokens_received,
        "USDC-c76f1f",
        0
    )

    sell_tx_hash = await proxy.send_transaction(sell_tx)
    print(f"Sell transaction: {sell_tx_hash}")

    await wait_for_confirmation(sell_tx_hash)

    # Calculate profit
    sell_result = await proxy.get_transaction(sell_tx_hash)
    usdc_received = parse_output_amount(sell_result)

    profit = usdc_received - amount
    profit_pct = (profit / amount) * 100

    return {
        "buy_tx": buy_tx_hash,
        "sell_tx": sell_tx_hash,
        "amount_in": amount,
        "amount_out": usdc_received,
        "profit": profit,
        "profit_pct": profit_pct,
        "execution_time": 12  # seconds
    }
```

## Transaction Management

### Nonce Management

```python
class NonceManager:
    """
    Manage transaction nonces for reliable submission
    """
    def __init__(self, address: str, proxy: ProxyNetworkProvider):
        self.address = address
        self.proxy = proxy
        self.current_nonce = None
        self.lock = asyncio.Lock()

    async def get_next_nonce(self) -> int:
        async with self.lock:
            if self.current_nonce is None:
                account = await self.proxy.get_account(Address.from_bech32(self.address))
                self.current_nonce = account.nonce

            nonce = self.current_nonce
            self.current_nonce += 1
            return nonce

    async def reset(self):
        async with self.lock:
            self.current_nonce = None
```

### Gas Estimation

```python
def estimate_gas(transaction_type: str, complexity: str = "normal") -> int:
    """
    Estimate gas needed for different transaction types
    """
    base_gas = {
        "transfer": 50_000,
        "esdt_transfer": 500_000,
        "swap": 10_000_000,
        "add_liquidity": 15_000_000,
        "remove_liquidity": 12_000_000,
        "stake": 8_000_000,
        "claim": 6_000_000,
        "smart_contract": 20_000_000
    }

    multiplier = {
        "simple": 1.0,
        "normal": 1.2,
        "complex": 1.5
    }

    return int(base_gas.get(transaction_type, 5_000_000) * multiplier.get(complexity, 1.2))
```

### Transaction Monitoring

```python
async def wait_for_confirmation(
    tx_hash: str,
    timeout: int = 30,
    proxy: ProxyNetworkProvider = None
):
    """
    Wait for transaction to be confirmed
    """
    if proxy is None:
        proxy = ProxyNetworkProvider("https://devnet-gateway.multiversx.com")

    start_time = time.time()

    while time.time() - start_time < timeout:
        try:
            tx_status = await proxy.get_transaction_status(tx_hash)

            if tx_status.status == "success":
                return True
            elif tx_status.status == "fail":
                raise Exception(f"Transaction failed: {tx_hash}")

        except Exception as e:
            pass

        await asyncio.sleep(1)

    raise TimeoutError(f"Transaction {tx_hash} not confirmed within {timeout}s")
```

## Price Feed Integration

### Real-Time Price Monitoring

```python
class PriceFeedMonitor:
    """
    Monitor real-time prices from xExchange
    """
    def __init__(self, token_pairs: List[str]):
        self.token_pairs = token_pairs
        self.prices = {}
        self.websocket = None

    async def start(self):
        """
        Start WebSocket connection for real-time prices
        """
        uri = "wss://devnet-api.multiversx.com/prices/realtime"

        async with websockets.connect(uri) as websocket:
            self.websocket = websocket

            # Subscribe to token pairs
            await websocket.send(json.dumps({
                "action": "subscribe",
                "pairs": self.token_pairs
            }))

            # Listen for price updates
            while True:
                message = await websocket.recv()
                data = json.loads(message)

                if data["type"] == "price_update":
                    self.prices[data["pair"]] = {
                        "price": float(data["price"]),
                        "volume_24h": float(data["volume"]),
                        "liquidity": float(data["liquidity"]),
                        "timestamp": data["timestamp"]
                    }

                    # Trigger agent analysis if significant price change
                    if data.get("change_pct", 0) > 2.0:
                        await self.trigger_analysis(data["pair"])

    async def trigger_analysis(self, pair: str):
        """
        Trigger agent analysis on significant price movement
        """
        # Signal to LangGraph workflow
        await agent_coordinator.trigger_market_analysis(pair)
```

## Security Considerations

### Private Key Management

```python
# NEVER store private keys in code
# Use environment variables or secure key management

from multiversx_sdk import UserSigner

# Load from secure storage
signer = UserSigner.from_pem_file("path/to/secure/wallet.pem")

# Or use delegated signing (recommended for agent)
# User signs permission grant, agent uses delegated authority
```

### Transaction Signing

```python
async def sign_and_send_transaction(
    transaction: Transaction,
    signer: UserSigner,
    agent_auth_contract: str
):
    """
    Sign transaction with agent authorization check
    """
    # Verify agent has permission before signing
    is_authorized = await check_agent_permission(
        agent_auth_contract,
        signer.get_address(),
        transaction
    )

    if not is_authorized:
        raise PermissionError("Agent not authorized for this action")

    # Sign and send
    transaction.signature = signer.sign(transaction.serialize())

    proxy = ProxyNetworkProvider("https://devnet-gateway.multiversx.com")
    tx_hash = await proxy.send_transaction(transaction)

    # Record in audit trail
    await record_transaction_audit(
        agent_auth_contract,
        signer.get_address(),
        tx_hash,
        transaction
    )

    return tx_hash
```

## Testnet Configuration

```python
# MultiversX Devnet (for development)
DEVNET_CONFIG = {
    "gateway": "https://devnet-gateway.multiversx.com",
    "api": "https://devnet-api.multiversx.com",
    "explorer": "https://devnet-explorer.multiversx.com",
    "chain_id": "D",
    "gas_price": 1000000000,  # 0.000000001 EGLD per gas unit
}

# Test tokens (devnet)
TEST_TOKENS = {
    "WEGLD": "WEGLD-bd4d79",
    "USDC": "USDC-c76f1f",
    "MEX": "MEX-455c57",
    "JEW": "JEW-abcdef"  # Example
}

# Test DEX contracts
TEST_DEX = {
    "xexchange_router": "erd1qqqqqqqqqqqqqpgqq66xk9gfr4esuhem3jru86wg5hvp33a62jps2fy57p",
    "jewelswap_router": "erd1qqqqqqqqqqqqqpgq..."  # Example
}
```
