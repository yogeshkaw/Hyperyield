"""Smart Contract Integration Service for Permission Validation and Trade Execution."""

from typing import Optional, Dict, List, Any
from datetime import datetime
import structlog
from multiversx_sdk import (
    Address,
    Transaction,
    TransactionComputer,
    UserSigner,
    SmartContractTransactionsFactory,
    SmartContractQuery,
    ProxyNetworkProvider
)
from multiversx_sdk.abi import Abi, AbiDefinition
from multiversx_sdk.core.transaction_builders import ContractCallBuilder

from src.config.settings import settings

logger = structlog.get_logger()


class SmartContractService:
    """
    Service for interacting with MultiversX smart contracts.

    Features:
    - Permission contract validation
    - On-chain trade validation
    - Blockchain audit trail
    - Transaction signing and broadcasting
    """

    def __init__(self):
        self.network_provider = ProxyNetworkProvider(settings.multiversx_gateway_url)
        self.chain_id = "D" if settings.multiversx_network == "devnet" else "1"
        self.permission_contract_address = self._get_permission_contract_address()
        self.xexchange_router_address = Address.from_bech32(settings.xexchange_router)

    def _get_permission_contract_address(self) -> Optional[Address]:
        """Get permission contract address from settings."""
        if settings.agent_auth_contract:
            try:
                return Address.from_bech32(settings.agent_auth_contract)
            except Exception as e:
                logger.warning("Invalid permission contract address", error=str(e))
        return None

    async def verify_trading_permission(
        self,
        user_address: str,
        token_id: str,
        amount: int
    ) -> Dict[str, Any]:
        """
        Verify user has permission to trade on-chain.

        Args:
            user_address: User's MultiversX address
            token_id: Token identifier to trade
            amount: Amount to trade

        Returns:
            Permission validation result with details
        """
        try:
            if not self.permission_contract_address:
                logger.warning("Permission contract not configured, allowing trade")
                return {
                    "allowed": True,
                    "reason": "No permission contract configured",
                    "verified_on_chain": False
                }

            # Build query to check permissions
            query = SmartContractQuery(
                contract=self.permission_contract_address,
                function="canTrade",
                arguments=[
                    Address.from_bech32(user_address),
                    token_id.encode(),
                    amount
                ]
            )

            # Execute query
            response = await self.network_provider.query_contract(query)

            # Parse response
            can_trade = self._parse_bool_response(response)

            logger.info(
                "Permission verified on-chain",
                user=user_address,
                token=token_id,
                allowed=can_trade
            )

            return {
                "allowed": can_trade,
                "reason": "Verified on-chain" if can_trade else "Permission denied by contract",
                "verified_on_chain": True,
                "contract_address": self.permission_contract_address.to_bech32()
            }

        except Exception as e:
            logger.error("Permission verification failed", error=str(e))
            # Fail open for development, fail closed for production
            return {
                "allowed": settings.debug,
                "reason": f"Verification error: {str(e)}",
                "verified_on_chain": False,
                "error": str(e)
            }

    async def validate_trade_parameters(
        self,
        from_token: str,
        to_token: str,
        amount_in: int,
        amount_out_min: int,
        user_address: str
    ) -> Dict[str, Any]:
        """
        Validate trade parameters on-chain before execution.

        Args:
            from_token: Source token ID
            to_token: Destination token ID
            amount_in: Input amount
            amount_out_min: Minimum output amount
            user_address: User's address

        Returns:
            Validation result with details
        """
        try:
            # Check user has permission
            permission_check = await self.verify_trading_permission(
                user_address, from_token, amount_in
            )

            if not permission_check["allowed"]:
                return {
                    "valid": False,
                    "reason": "Trading permission denied",
                    "details": permission_check
                }

            # Query xExchange router for swap validation
            query = SmartContractQuery(
                contract=self.xexchange_router_address,
                function="getAmountOut",
                arguments=[
                    from_token.encode(),
                    to_token.encode(),
                    amount_in
                ]
            )

            response = await self.network_provider.query_contract(query)
            expected_amount_out = self._parse_int_response(response)

            # Validate slippage
            if expected_amount_out < amount_out_min:
                return {
                    "valid": False,
                    "reason": "Slippage too high",
                    "expected_amount": expected_amount_out,
                    "minimum_requested": amount_out_min
                }

            logger.info(
                "Trade parameters validated",
                from_token=from_token,
                to_token=to_token,
                expected_out=expected_amount_out
            )

            return {
                "valid": True,
                "expected_amount_out": expected_amount_out,
                "slippage_ok": True,
                "permission_verified": True
            }

        except Exception as e:
            logger.error("Trade validation failed", error=str(e))
            return {
                "valid": False,
                "reason": f"Validation error: {str(e)}",
                "error": str(e)
            }

    async def create_swap_transaction(
        self,
        user_address: str,
        from_token: str,
        to_token: str,
        amount_in: int,
        amount_out_min: int,
        deadline: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Create a swap transaction for the xExchange router.

        Args:
            user_address: User's MultiversX address
            from_token: Source token ID
            to_token: Destination token ID
            amount_in: Input amount
            amount_out_min: Minimum output amount
            deadline: Transaction deadline timestamp

        Returns:
            Transaction object ready for signing
        """
        try:
            # Validate parameters first
            validation = await self.validate_trade_parameters(
                from_token, to_token, amount_in, amount_out_min, user_address
            )

            if not validation["valid"]:
                raise ValueError(f"Trade validation failed: {validation['reason']}")

            # Get user account from network
            user_addr = Address.from_bech32(user_address)
            account = await self.network_provider.get_account(user_addr)

            # Set deadline (default 10 minutes from now)
            if not deadline:
                deadline = int(datetime.utcnow().timestamp()) + 600

            # Build swap transaction
            builder = ContractCallBuilder(
                config=None,  # Use defaults
                contract=self.xexchange_router_address,
                function_name="swapTokensFixedInput",
                caller=user_addr,
                call_arguments=[
                    from_token,
                    to_token,
                    amount_in,
                    amount_out_min,
                    deadline
                ],
                gas_limit=20_000_000,  # 20M gas for swap
                esdt_transfers=[]  # Will be added by user's wallet
            )

            transaction = builder.build()
            transaction.nonce = account.nonce
            transaction.chain_id = self.chain_id

            # Create audit trail entry
            audit_entry = await self.create_audit_trail_entry(
                transaction_type="swap",
                user_address=user_address,
                details={
                    "from_token": from_token,
                    "to_token": to_token,
                    "amount_in": amount_in,
                    "amount_out_min": amount_out_min,
                    "deadline": deadline,
                    "validation": validation
                }
            )

            logger.info(
                "Swap transaction created",
                user=user_address,
                from_token=from_token,
                to_token=to_token,
                audit_id=audit_entry["id"]
            )

            # Return transaction details
            transaction_computer = TransactionComputer()
            serialized_tx = transaction_computer.compute_bytes_for_signing(transaction)

            return {
                "transaction": {
                    "nonce": transaction.nonce,
                    "value": str(transaction.value),
                    "receiver": transaction.receiver,
                    "sender": transaction.sender,
                    "gasPrice": transaction.gas_price,
                    "gasLimit": transaction.gas_limit,
                    "data": transaction.data.decode() if transaction.data else "",
                    "chainID": transaction.chain_id,
                    "version": transaction.version
                },
                "serialized_for_signing": serialized_tx.hex(),
                "audit_trail_id": audit_entry["id"],
                "expected_amount_out": validation["expected_amount_out"]
            }

        except Exception as e:
            logger.error("Failed to create swap transaction", error=str(e))
            raise

    async def create_audit_trail_entry(
        self,
        transaction_type: str,
        user_address: str,
        details: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create an audit trail entry for blockchain operations.

        Args:
            transaction_type: Type of transaction (swap, permission_grant, etc.)
            user_address: User's address
            details: Additional details to log

        Returns:
            Audit trail entry with ID
        """
        entry = {
            "id": f"audit_{int(datetime.utcnow().timestamp() * 1000)}",
            "type": transaction_type,
            "user_address": user_address,
            "timestamp": datetime.utcnow().isoformat(),
            "network": settings.multiversx_network,
            "details": details,
            "status": "pending"
        }

        # In production, store this in database
        logger.info(
            "Audit trail entry created",
            audit_id=entry["id"],
            type=transaction_type,
            user=user_address
        )

        return entry

    async def update_audit_trail(
        self,
        audit_id: str,
        transaction_hash: Optional[str] = None,
        status: str = "completed",
        result: Optional[Dict] = None
    ) -> None:
        """
        Update audit trail entry with transaction result.

        Args:
            audit_id: Audit trail entry ID
            transaction_hash: Blockchain transaction hash
            status: New status (completed, failed, etc.)
            result: Transaction result details
        """
        logger.info(
            "Audit trail updated",
            audit_id=audit_id,
            tx_hash=transaction_hash,
            status=status
        )

        # In production, update database entry

    async def verify_transaction_status(
        self,
        transaction_hash: str
    ) -> Dict[str, Any]:
        """
        Verify transaction status on blockchain.

        Args:
            transaction_hash: Transaction hash to check

        Returns:
            Transaction status and details
        """
        try:
            tx_status = await self.network_provider.get_transaction_status(transaction_hash)

            return {
                "hash": transaction_hash,
                "status": tx_status.status,
                "is_completed": tx_status.is_completed,
                "is_successful": tx_status.is_successful
            }

        except Exception as e:
            logger.error("Failed to verify transaction", tx_hash=transaction_hash, error=str(e))
            return {
                "hash": transaction_hash,
                "status": "unknown",
                "error": str(e)
            }

    def _parse_bool_response(self, response: Any) -> bool:
        """Parse boolean response from contract query."""
        try:
            if hasattr(response, 'return_data') and response.return_data:
                # First item in return_data is typically the result
                data = response.return_data[0]
                # MultiversX returns 01 for true, 00 for false
                return data == b'\x01' or data == "01"
            return False
        except Exception:
            return False

    def _parse_int_response(self, response: Any) -> int:
        """Parse integer response from contract query."""
        try:
            if hasattr(response, 'return_data') and response.return_data:
                data = response.return_data[0]
                if isinstance(data, bytes):
                    return int.from_bytes(data, byteorder='big')
                return int(data)
            return 0
        except Exception:
            return 0


# Global service instance
smart_contract_service = SmartContractService()
