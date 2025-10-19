"""Transaction service for demo transaction tracking."""
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from enum import Enum
import uuid
import random
import structlog

logger = structlog.get_logger()


class TransactionStatus(str, Enum):
    """Transaction status enum."""
    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"


class TransactionType(str, Enum):
    """Transaction type enum."""
    SWAP = "swap"
    ADD_LIQUIDITY = "add_liquidity"
    REMOVE_LIQUIDITY = "remove_liquidity"
    TRANSFER = "transfer"


class TransactionService:
    """Service for managing demo transactions."""

    def __init__(self):
        # In-memory storage for transactions
        self._transactions: Dict[str, List[Dict]] = {}  # address -> transactions
        self._tx_by_hash: Dict[str, Dict] = {}  # tx_hash -> transaction

    def generate_tx_hash(self) -> str:
        """Generate a demo transaction hash."""
        return "0x" + ''.join(random.choices('0123456789abcdef', k=64))

    async def create_transaction(
        self,
        wallet_address: str,
        tx_type: TransactionType,
        from_token: str,
        to_token: str,
        from_amount: float,
        to_amount: float,
        status: TransactionStatus = TransactionStatus.PENDING
    ) -> Dict:
        """
        Create a new demo transaction.

        Returns:
            Transaction data
        """
        tx_hash = self.generate_tx_hash()
        tx_id = str(uuid.uuid4())

        transaction = {
            "id": tx_id,
            "tx_hash": tx_hash,
            "type": tx_type.value,
            "from_token": from_token,
            "to_token": to_token,
            "from_amount": from_amount,
            "to_amount": to_amount,
            "status": status.value,
            "timestamp": datetime.utcnow().isoformat(),
            "wallet_address": wallet_address,
            "network": "devnet",
            "gas_used": round(random.uniform(0.0001, 0.001), 6),
            "explorer_url": f"https://devnet-explorer.multiversx.com/transactions/{tx_hash}"
        }

        # Store transaction
        if wallet_address not in self._transactions:
            self._transactions[wallet_address] = []

        self._transactions[wallet_address].insert(0, transaction)  # Most recent first
        self._tx_by_hash[tx_hash] = transaction

        logger.info(
            "Transaction created",
            tx_hash=tx_hash[:10] + "...",
            type=tx_type.value,
            from_token=from_token,
            to_token=to_token,
            status=status.value
        )

        return transaction

    async def get_transaction_history(
        self,
        wallet_address: str,
        limit: int = 50,
        tx_type: Optional[TransactionType] = None
    ) -> List[Dict]:
        """Get transaction history for a wallet."""
        transactions = self._transactions.get(wallet_address, [])

        # Filter by type if specified
        if tx_type:
            transactions = [tx for tx in transactions if tx["type"] == tx_type.value]

        # Apply limit
        return transactions[:limit]

    async def get_transaction(self, tx_hash: str) -> Optional[Dict]:
        """Get transaction by hash."""
        return self._tx_by_hash.get(tx_hash)

    async def update_transaction_status(
        self,
        tx_hash: str,
        status: TransactionStatus
    ) -> Optional[Dict]:
        """Update transaction status."""
        if tx_hash in self._tx_by_hash:
            transaction = self._tx_by_hash[tx_hash]
            transaction["status"] = status.value
            transaction["updated_at"] = datetime.utcnow().isoformat()

            logger.info(
                "Transaction status updated",
                tx_hash=tx_hash[:10] + "...",
                status=status.value
            )

            return transaction
        return None

    async def simulate_transaction_confirmation(self, tx_hash: str, delay: int = 3):
        """Simulate transaction confirmation after delay (seconds)."""
        import asyncio
        await asyncio.sleep(delay)
        return await self.update_transaction_status(tx_hash, TransactionStatus.SUCCESS)

    async def get_transaction_stats(self, wallet_address: str) -> Dict:
        """Get transaction statistics for a wallet."""
        transactions = self._transactions.get(wallet_address, [])

        if not transactions:
            return {
                "total": 0,
                "pending": 0,
                "success": 0,
                "failed": 0,
                "total_volume_usd": 0
            }

        stats = {
            "total": len(transactions),
            "pending": sum(1 for tx in transactions if tx["status"] == "pending"),
            "success": sum(1 for tx in transactions if tx["status"] == "success"),
            "failed": sum(1 for tx in transactions if tx["status"] == "failed"),
            "total_volume_usd": 0  # Would calculate from amounts
        }

        return stats

    async def generate_demo_transactions(self, wallet_address: str, count: int = 10):
        """Generate demo transaction history for testing."""
        tx_types = [TransactionType.SWAP, TransactionType.ADD_LIQUIDITY, TransactionType.REMOVE_LIQUIDITY]
        token_pairs = [
            ("EGLD-000000", "MEX-455c57"),
            ("USDC-c76f1f", "WEGLD-bd4d79"),
            ("WEGLD-bd4d79", "MEX-455c57"),
            ("EGLD-000000", "USDC-c76f1f")
        ]

        statuses = [
            TransactionStatus.SUCCESS,
            TransactionStatus.SUCCESS,
            TransactionStatus.SUCCESS,
            TransactionStatus.SUCCESS,
            TransactionStatus.SUCCESS,
            TransactionStatus.PENDING
        ]

        for i in range(count):
            tx_type = random.choice(tx_types)
            from_token, to_token = random.choice(token_pairs)
            status = random.choice(statuses)

            # Generate random amounts
            from_amount = round(random.uniform(0.1, 10), 4)
            to_amount = round(from_amount * random.uniform(5000, 10000), 4)

            await self.create_transaction(
                wallet_address=wallet_address,
                tx_type=tx_type,
                from_token=from_token,
                to_token=to_token,
                from_amount=from_amount,
                to_amount=to_amount,
                status=status
            )


# Global instance
transaction_service = TransactionService()
