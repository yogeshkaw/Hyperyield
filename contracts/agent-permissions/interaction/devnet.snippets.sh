#!/bin/bash

# HyperYield Agent Permissions - MultiversX Devnet Deployment Scripts

WALLET_PEM="${WALLET_PEM:-~/multiversx-sdk/testwallets/latest/users/alice.pem}"
PROXY="https://devnet-gateway.multiversx.com"
CHAIN_ID="D"

# Build contract
build() {
    echo "Building contract..."
    cd .. && sc-meta all build --locked && cd interaction
}

# Deploy contract
deploy() {
    echo "Deploying contract to devnet..."

    mxpy contract deploy \
        --bytecode=../output/agent-permissions.wasm \
        --pem=${WALLET_PEM} \
        --proxy=${PROXY} \
        --chain=${CHAIN_ID} \
        --gas-limit=60000000 \
        --send \
        --recall-nonce \
        --outfile=devnet-deploy.interaction.json

    echo "Contract deployed! Check devnet-deploy.interaction.json for address"
}

# Grant permission
grant_permission() {
    AGENT_ID="0x6167656e745f353530653834303000" # "agent_550e8400"
    CREDENTIAL_ID="0x76633a687970657279696564643a31323300" # "vc:hyperyield:123"
    CREDENTIAL_DATA="0x7b7d00" # "{}"
    MAX_TRADE="100000000000000000000" # 100 EGLD (18 decimals)
    MAX_DAILY="5000000000000000000000" # 5000 EGLD
    MAX_SLIPPAGE="100" # 1%
    STOP_LOSS="500" # 5%
    MAX_LEVERAGE="100" # 1x
    DURATION="86400" # 24 hours

    mxpy contract call ${CONTRACT_ADDRESS} \
        --function=grantPermission \
        --arguments ${AGENT_ID} ${CREDENTIAL_ID} ${CREDENTIAL_DATA} ${MAX_TRADE} ${MAX_DAILY} ${MAX_SLIPPAGE} ${STOP_LOSS} ${MAX_LEVERAGE} ${DURATION} \
        --pem=${WALLET_PEM} \
        --proxy=${PROXY} \
        --chain=${CHAIN_ID} \
        --gas-limit=10000000 \
        --send \
        --recall-nonce
}

# Revoke permission
revoke_permission() {
    PERMISSION_ID="$1"

    mxpy contract call ${CONTRACT_ADDRESS} \
        --function=revokePermission \
        --arguments ${PERMISSION_ID} \
        --pem=${WALLET_PEM} \
        --proxy=${PROXY} \
        --chain=${CHAIN_ID} \
        --gas-limit=5000000 \
        --send \
        --recall-nonce
}

# Validate permission
validate_permission() {
    PERMISSION_ID="$1"
    TRADE_AMOUNT="$2" # In wei (18 decimals)

    mxpy contract query ${CONTRACT_ADDRESS} \
        --function=validatePermission \
        --arguments ${PERMISSION_ID} ${TRADE_AMOUNT} \
        --proxy=${PROXY}
}

# Get permission
get_permission() {
    PERMISSION_ID="$1"

    mxpy contract query ${CONTRACT_ADDRESS} \
        --function=getPermission \
        --arguments ${PERMISSION_ID} \
        --proxy=${PROXY}
}

# Get user permissions
get_user_permissions() {
    USER_ADDRESS="$1"

    mxpy contract query ${CONTRACT_ADDRESS} \
        --function=getUserPermissions \
        --arguments ${USER_ADDRESS} \
        --proxy=${PROXY}
}

# Get total permissions
get_total_permissions() {
    mxpy contract query ${CONTRACT_ADDRESS} \
        --function=getTotalPermissions \
        --proxy=${PROXY}
}

# Upgrade contract
upgrade() {
    mxpy contract upgrade ${CONTRACT_ADDRESS} \
        --bytecode=../output/agent-permissions.wasm \
        --pem=${WALLET_PEM} \
        --proxy=${PROXY} \
        --chain=${CHAIN_ID} \
        --gas-limit=60000000 \
        --send \
        --recall-nonce
}

# Show help
help() {
    echo "HyperYield Agent Permissions - Devnet Interaction"
    echo ""
    echo "Usage: ./devnet.snippets.sh [command]"
    echo ""
    echo "Commands:"
    echo "  build                          Build the contract"
    echo "  deploy                         Deploy contract to devnet"
    echo "  grant_permission               Grant a permission"
    echo "  revoke_permission [id]         Revoke permission by ID"
    echo "  validate_permission [id] [amt] Validate permission"
    echo "  get_permission [id]            Get permission by ID"
    echo "  get_user_permissions [addr]    Get user's permissions"
    echo "  get_total_permissions          Get total permissions count"
    echo "  upgrade                        Upgrade contract"
    echo ""
    echo "Environment Variables:"
    echo "  WALLET_PEM       Path to wallet PEM file"
    echo "  CONTRACT_ADDRESS Deployed contract address"
}

# Main
case "$1" in
    build) build ;;
    deploy) deploy ;;
    grant_permission) grant_permission ;;
    revoke_permission) revoke_permission "$2" ;;
    validate_permission) validate_permission "$2" "$3" ;;
    get_permission) get_permission "$2" ;;
    get_user_permissions) get_user_permissions "$2" ;;
    get_total_permissions) get_total_permissions ;;
    upgrade) upgrade ;;
    *) help ;;
esac
