"""MultiversX blockchain service."""
from multiversx_sdk import Address, Transaction, ProxyNetworkProvider
from typing import Optional, Dict
import structlog

from src.config.settings import settings

logger = structlog.get_logger()


class MultiversXService:
    """MultiversX blockchain interaction service."""

    def __init__(self):
        self.proxy = ProxyNetworkProvider(settings.multiversx_gateway_url)
        self.network_config = None

    async def init(self):
        """Initialize network configuration."""
        try:
            self.network_config = await self.proxy.get_network_config()
            logger.info("MultiversX service initialized", network=settings.multiversx_network)
        except Exception as e:
            logger.error("MultiversX initialization failed", error=str(e))
            raise

    async def get_account(self, address: str) -> Dict:
        """Get account information."""
        try:
            addr = Address.from_bech32(address)
            account = await self.proxy.get_account(addr)

            return {
                "address": address,
                "balance": account.balance,
                "nonce": account.nonce,
                "shard": addr.get_shard()
            }
        except Exception as e:
            logger.error("Get account failed", address=address, error=str(e))
            raise

    async def get_token_balance(self, address: str, token_identifier: str) -> int:
        """Get ESDT token balance."""
        try:
            addr = Address.from_bech32(address)
            tokens = await self.proxy.get_fungible_tokens(addr, token_identifier)

            if tokens:
                return int(tokens[0].balance)
            return 0
        except Exception as e:
            logger.error("Get token balance failed", address=address, token=token_identifier, error=str(e))
            return 0

    async def estimate_gas(self, transaction_type: str) -> int:
        """Estimate gas for transaction type."""
        gas_estimates = {
            "transfer": 50_000,
            "esdt_transfer": 500_000,
            "swap": 10_000_000,
            "add_liquidity": 15_000_000,
            "remove_liquidity": 12_000_000,
            "stake": 8_000_000,
            "claim": 6_000_000
        }
        return gas_estimates.get(transaction_type, 5_000_000)

    async def submit_transaction(self, transaction: Transaction) -> str:
        """Submit transaction to network."""
        try:
            tx_hash = await self.proxy.send_transaction(transaction)
            logger.info("Transaction submitted", tx_hash=tx_hash)
            return tx_hash
        except Exception as e:
            logger.error("Transaction submission failed", error=str(e))
            raise

    async def get_transaction_status(self, tx_hash: str) -> Dict:
        """Get transaction status."""
        try:
            tx = await self.proxy.get_transaction(tx_hash)

            return {
                "hash": tx_hash,
                "status": tx.status,
                "sender": tx.sender.bech32(),
                "receiver": tx.receiver.bech32(),
                "value": tx.value,
                "data": tx.data.decode() if tx.data else None
            }
        except Exception as e:
            logger.error("Get transaction status failed", tx_hash=tx_hash, error=str(e))
            raise


# Global service instance
multiversx_service = MultiversXService()
