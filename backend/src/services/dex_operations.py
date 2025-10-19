"""DEX Operations Service - xExchange Trading."""
from typing import Dict, Optional, Tuple
from decimal import Decimal
from multiversx_sdk import Address, Transaction, ProxyNetworkProvider
import structlog

from src.config.settings import settings
from src.services.multiversx import multiversx_service
from src.services.xexchange_service import xexchange_service

logger = structlog.get_logger()


class DEXOperations:
    """
    DEX operations service for xExchange.

    Handles:
    - Token swaps
    - Liquidity provision
    - Liquidity removal
    - Transaction construction
    """

    def __init__(self):
        self.router_address = settings.xexchange_router
        self.proxy = ProxyNetworkProvider(settings.multiversx_gateway_url)

    async def create_swap_transaction(
        self,
        sender_address: str,
        token_in: str,
        token_out: str,
        amount_in: int,
        min_amount_out: int,
        slippage_tolerance: Decimal = Decimal("0.5")
    ) -> Transaction:
        """
        Create swap transaction for xExchange.

        Args:
            sender_address: Sender wallet address
            token_in: Input token identifier
            token_out: Output token identifier
            amount_in: Input amount (in token units)
            min_amount_out: Minimum output amount (slippage protection)
            slippage_tolerance: Slippage tolerance percentage (default 0.5%)

        Returns:
            Unsigned transaction ready to sign
        """
        try:
            # Get account nonce
            sender = Address.from_bech32(sender_address)
            account = await self.proxy.get_account(sender)

            # Build swap data
            # Format: ESDTTransfer@<token>@<amount>@swapTokensFixedInput@<token_out>@<min_amount>
            data_parts = [
                "ESDTTransfer",
                token_in.encode().hex(),
                hex(amount_in)[2:],
                "swapTokensFixedInput",
                token_out.encode().hex(),
                hex(min_amount_out)[2:]
            ]

            data = "@".join(data_parts)

            # Estimate gas
            gas_limit = await multiversx_service.estimate_gas("swap")

            # Create transaction
            tx = Transaction(
                sender=sender,
                receiver=Address.from_bech32(self.router_address),
                value=0,
                gas_limit=gas_limit,
                data=data.encode(),
                nonce=account.nonce,
                chain_id=settings.multiversx_network
            )

            logger.info("Swap transaction created",
                       token_in=token_in,
                       token_out=token_out,
                       amount_in=amount_in,
                       sender=sender_address)

            return tx

        except Exception as e:
            logger.error("Create swap transaction failed", error=str(e))
            raise

    async def estimate_swap_output(
        self,
        token_in: str,
        token_out: str,
        amount_in: Decimal,
        slippage_tolerance: Decimal = Decimal("0.5")
    ) -> Tuple[Decimal, Decimal]:
        """
        Estimate swap output amount.

        Args:
            token_in: Input token
            token_out: Output token
            amount_in: Input amount in token units
            slippage_tolerance: Slippage tolerance percentage

        Returns:
            Tuple of (expected_output, min_output_with_slippage)
        """
        try:
            # Get pair data
            pair_data = await xexchange_service.get_pair_data(token_in, token_out)

            if not pair_data:
                raise Exception(f"Pair not found: {token_in}/{token_out}")

            # Calculate expected output based on price ratio
            # This is simplified - in production, use actual AMM formula with reserves
            if pair_data["firstTokenID"] == token_in:
                price_ratio = Decimal(str(pair_data["firstTokenPrice"]))
            else:
                price_ratio = Decimal(str(pair_data["secondTokenPrice"]))

            expected_output = amount_in * price_ratio

            # Apply slippage tolerance
            slippage_multiplier = Decimal("1") - (slippage_tolerance / Decimal("100"))
            min_output = expected_output * slippage_multiplier

            logger.info("Swap estimation",
                       token_in=token_in,
                       token_out=token_out,
                       amount_in=float(amount_in),
                       expected_output=float(expected_output),
                       min_output=float(min_output))

            return expected_output, min_output

        except Exception as e:
            logger.error("Estimate swap output failed", error=str(e))
            raise

    async def create_add_liquidity_transaction(
        self,
        sender_address: str,
        token_a: str,
        token_b: str,
        amount_a: int,
        amount_b: int,
        amount_a_min: int,
        amount_b_min: int
    ) -> Transaction:
        """
        Create add liquidity transaction.

        Args:
            sender_address: Sender wallet address
            token_a: First token identifier
            token_b: Second token identifier
            amount_a: Amount of token A
            amount_b: Amount of token B
            amount_a_min: Minimum amount A (slippage)
            amount_b_min: Minimum amount B (slippage)

        Returns:
            Unsigned transaction
        """
        try:
            sender = Address.from_bech32(sender_address)
            account = await self.proxy.get_account(sender)

            # Build MultiESDTNFTTransfer for adding liquidity
            # Format: MultiESDTNFTTransfer@<router>@02@<tokenA>@00@<amountA>@<tokenB>@00@<amountB>@addLiquidity@<minA>@<minB>
            router_hex = self.router_address[4:]  # Remove 'erd1' prefix

            data_parts = [
                "MultiESDTNFTTransfer",
                router_hex,
                "02",  # 2 tokens
                token_a.encode().hex(),
                "00",  # Nonce (0 for fungible)
                hex(amount_a)[2:],
                token_b.encode().hex(),
                "00",
                hex(amount_b)[2:],
                "addLiquidity",
                hex(amount_a_min)[2:],
                hex(amount_b_min)[2:]
            ]

            data = "@".join(data_parts)

            gas_limit = await multiversx_service.estimate_gas("add_liquidity")

            tx = Transaction(
                sender=sender,
                receiver=sender,  # Send to self for MultiESDTNFTTransfer
                value=0,
                gas_limit=gas_limit,
                data=data.encode(),
                nonce=account.nonce,
                chain_id=settings.multiversx_network
            )

            logger.info("Add liquidity transaction created",
                       token_a=token_a,
                       token_b=token_b,
                       sender=sender_address)

            return tx

        except Exception as e:
            logger.error("Create add liquidity transaction failed", error=str(e))
            raise

    async def create_remove_liquidity_transaction(
        self,
        sender_address: str,
        lp_token: str,
        lp_amount: int,
        token_a_min: int,
        token_b_min: int
    ) -> Transaction:
        """
        Create remove liquidity transaction.

        Args:
            sender_address: Sender wallet address
            lp_token: LP token identifier
            lp_amount: Amount of LP tokens to burn
            token_a_min: Minimum token A to receive
            token_b_min: Minimum token B to receive

        Returns:
            Unsigned transaction
        """
        try:
            sender = Address.from_bech32(sender_address)
            account = await self.proxy.get_account(sender)

            # Format: ESDTTransfer@<lpToken>@<amount>@removeLiquidity@<minA>@<minB>
            data_parts = [
                "ESDTTransfer",
                lp_token.encode().hex(),
                hex(lp_amount)[2:],
                "removeLiquidity",
                hex(token_a_min)[2:],
                hex(token_b_min)[2:]
            ]

            data = "@".join(data_parts)

            gas_limit = await multiversx_service.estimate_gas("remove_liquidity")

            tx = Transaction(
                sender=sender,
                receiver=Address.from_bech32(self.router_address),
                value=0,
                gas_limit=gas_limit,
                data=data.encode(),
                nonce=account.nonce,
                chain_id=settings.multiversx_network
            )

            logger.info("Remove liquidity transaction created",
                       lp_token=lp_token,
                       sender=sender_address)

            return tx

        except Exception as e:
            logger.error("Create remove liquidity transaction failed", error=str(e))
            raise

    async def execute_swap(
        self,
        transaction: Transaction,
        # Note: In production, you'd sign with user's private key
        # For security, signing should happen client-side or via secure key management
    ) -> Dict:
        """
        Execute swap transaction.

        Args:
            transaction: Signed transaction

        Returns:
            Transaction result
        """
        try:
            # Submit transaction
            tx_hash = await multiversx_service.submit_transaction(transaction)

            logger.info("Swap executed", tx_hash=tx_hash)

            return {
                "tx_hash": tx_hash,
                "status": "pending",
                "explorer_url": f"https://devnet-explorer.multiversx.com/transactions/{tx_hash}"
            }

        except Exception as e:
            logger.error("Execute swap failed", error=str(e))
            raise

    async def get_optimal_swap_route(
        self,
        token_in: str,
        token_out: str,
        amount_in: Decimal
    ) -> Optional[Dict]:
        """
        Find optimal swap route (may involve intermediate tokens).

        Args:
            token_in: Input token
            token_out: Output token
            amount_in: Input amount

        Returns:
            Optimal route information or None
        """
        try:
            # Check direct pair
            direct_pair = await xexchange_service.get_pair_data(token_in, token_out)

            if direct_pair:
                expected_out, min_out = await self.estimate_swap_output(
                    token_in, token_out, amount_in
                )

                return {
                    "route": "direct",
                    "path": [token_in, token_out],
                    "expected_output": float(expected_out),
                    "min_output": float(min_out),
                    "pair_address": direct_pair["address"]
                }

            # TODO: Implement multi-hop routing (e.g., TOKEN -> WEGLD -> TOKEN)
            # For now, return None if no direct pair exists

            logger.warning("No direct pair found", token_in=token_in, token_out=token_out)
            return None

        except Exception as e:
            logger.error("Get optimal route failed", error=str(e))
            return None


# Global service instance
dex_operations = DEXOperations()
