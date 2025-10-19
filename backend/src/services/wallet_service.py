"""Wallet service for devnet/demo wallet management."""
import asyncio
from typing import Optional, Dict, List
from datetime import datetime, timedelta
import random
import structlog

logger = structlog.get_logger()


class WalletService:
    """Service for managing demo wallet connections and balances."""

    def __init__(self):
        # In-memory storage for demo wallets
        self._wallets: Dict[str, Dict] = {}
        self._session_tokens: Dict[str, str] = {}  # token -> address

    def generate_demo_address(self, method: str = "extension") -> str:
        """Generate a demo MultiversX devnet address."""
        # Format: erd1 + 62 hex characters
        random_hex = ''.join(random.choices('0123456789abcdef', k=62))
        return f"erd1{random_hex}"

    async def connect_wallet(
        self,
        method: str = "extension",
        address: Optional[str] = None
    ) -> Dict:
        """
        Simulate wallet connection for demo/devnet.

        Args:
            method: Connection method (extension, walletconnect, ledger, web)
            address: Optional specific address to use

        Returns:
            Dict with wallet info
        """
        # Generate demo address if not provided
        if not address:
            address = self.generate_demo_address(method)

        # Generate demo balance (between 10-1000 EGLD)
        balance = round(random.uniform(10, 1000), 4)

        # Store wallet info
        wallet_info = {
            "address": address,
            "balance": balance,
            "method": method,
            "network": "devnet",
            "connected_at": datetime.utcnow().isoformat(),
            "tokens": self._generate_demo_tokens()
        }

        self._wallets[address] = wallet_info

        logger.info(
            "Demo wallet connected",
            address=address[:10] + "...",
            method=method,
            balance=balance
        )

        return wallet_info

    def _generate_demo_tokens(self) -> List[Dict]:
        """Generate demo token holdings."""
        tokens = [
            {
                "token_id": "EGLD-000000",
                "symbol": "EGLD",
                "balance": round(random.uniform(10, 100), 4),
                "value_usd": 0  # Will be calculated with real price
            },
            {
                "token_id": "MEX-455c57",
                "symbol": "MEX",
                "balance": round(random.uniform(10000, 100000), 2),
                "value_usd": 0
            },
            {
                "token_id": "USDC-c76f1f",
                "symbol": "USDC",
                "balance": round(random.uniform(1000, 10000), 2),
                "value_usd": 0
            },
            {
                "token_id": "WEGLD-bd4d79",
                "symbol": "WEGLD",
                "balance": round(random.uniform(5, 50), 4),
                "value_usd": 0
            }
        ]
        return tokens

    async def get_wallet_balance(self, address: str) -> Dict:
        """Get wallet balance (demo data)."""
        if address in self._wallets:
            wallet = self._wallets[address]
            return {
                "address": address,
                "balance": wallet["balance"],
                "tokens": wallet["tokens"],
                "network": "devnet"
            }

        # Return demo data for unknown wallet
        return {
            "address": address,
            "balance": round(random.uniform(10, 1000), 4),
            "tokens": self._generate_demo_tokens(),
            "network": "devnet"
        }

    async def disconnect_wallet(self, address: str) -> bool:
        """Disconnect wallet."""
        if address in self._wallets:
            del self._wallets[address]
            logger.info("Demo wallet disconnected", address=address[:10] + "...")
            return True
        return False

    async def get_wallet_info(self, address: str) -> Optional[Dict]:
        """Get wallet information."""
        return self._wallets.get(address)

    async def update_token_balance(
        self,
        address: str,
        token_id: str,
        new_balance: float
    ) -> bool:
        """Update token balance for demo wallet."""
        if address not in self._wallets:
            return False

        wallet = self._wallets[address]
        for token in wallet["tokens"]:
            if token["token_id"] == token_id:
                token["balance"] = new_balance
                logger.info(
                    "Token balance updated",
                    address=address[:10] + "...",
                    token=token_id,
                    new_balance=new_balance
                )
                return True

        # Add new token if not found
        symbol = token_id.split('-')[0]
        wallet["tokens"].append({
            "token_id": token_id,
            "symbol": symbol,
            "balance": new_balance,
            "value_usd": 0
        })
        return True


# Global instance
wallet_service = WalletService()
