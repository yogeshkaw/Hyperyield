"""Autoscale Protocol Service."""
import httpx
from typing import Dict, List, Optional
from datetime import datetime
from decimal import Decimal
import structlog

from src.config.settings import settings
from src.services.cache import cache_manager

logger = structlog.get_logger()


class AutoscaleService:
    """
    Autoscale Protocol integration service.

    Autoscale is focused on:
    - Automated liquidity management
    - Dynamic fee optimization
    - Concentrated liquidity positions
    - Yield optimization strategies
    """

    def __init__(self):
        self.router_address = settings.autoscale_router
        self.api_url = settings.autoscale_api_url
        self._client = None
        self.dex_name = "Autoscale"

    @property
    def client(self):
        """Lazy-initialize httpx client."""
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=30.0)
        return self._client

    async def close(self):
        """Close HTTP client."""
        if self._client is not None:
            await self._client.aclose()

    async def get_token_price(self, token_id: str) -> Optional[Decimal]:
        """
        Get current token price in USD.

        Args:
            token_id: Token identifier

        Returns:
            Price in USD or None if not found
        """
        cache_key = f"autoscale:price:{token_id}"

        cached = await cache_manager.get(cache_key)
        if cached:
            return Decimal(cached)

        try:
            pairs = await self.get_all_pairs(limit=100)

            for pair in pairs:
                if pair.get("firstTokenID") == token_id:
                    price = Decimal(str(pair.get("firstTokenPriceUSD", 0)))
                    if price > 0:
                        await cache_manager.set(cache_key, str(price), ttl=30)
                        logger.info("Autoscale token price", token=token_id, price=float(price))
                        return price

                if pair.get("secondTokenID") == token_id:
                    price = Decimal(str(pair.get("secondTokenPriceUSD", 0)))
                    if price > 0:
                        await cache_manager.set(cache_key, str(price), ttl=30)
                        logger.info("Autoscale token price", token=token_id, price=float(price))
                        return price

            logger.warning("Token not found on Autoscale", token=token_id)
            return None

        except Exception as e:
            logger.error("Get Autoscale token price failed", token=token_id, error=str(e))
            return None

    async def get_pair_data(self, base_token: str, quote_token: str) -> Optional[Dict]:
        """
        Get trading pair data.

        Args:
            base_token: Base token ID
            quote_token: Quote token ID

        Returns:
            Pair data including price, liquidity, volume, APY
        """
        cache_key = f"autoscale:pair:{base_token}:{quote_token}"

        cached = await cache_manager.get(cache_key)
        if cached:
            import json
            return json.loads(cached)

        try:
            pairs = await self.get_all_pairs(limit=200)

            for pair in pairs:
                first_token = pair.get("firstTokenID")
                second_token = pair.get("secondTokenID")

                if (first_token == base_token and second_token == quote_token) or \
                   (first_token == quote_token and second_token == base_token):

                    import json
                    await cache_manager.set(cache_key, json.dumps(pair), ttl=60)

                    logger.info("Autoscale pair data",
                               base=base_token,
                               quote=quote_token,
                               tvl=pair.get("totalValueLockedUSD"),
                               apy=pair.get("estimated_apy"))

                    return pair

            logger.warning("Pair not found on Autoscale",
                          base=base_token,
                          quote=quote_token)
            return None

        except Exception as e:
            logger.error("Get Autoscale pair data failed", error=str(e))
            return None

    async def get_all_pairs(self, limit: int = 50) -> List[Dict]:
        """
        Get all liquidity pools sorted by APY.

        Args:
            limit: Maximum number of pairs to return

        Returns:
            List of pair data with APY calculations
        """
        cache_key = f"autoscale:pairs:all:{limit}"

        cached = await cache_manager.get(cache_key)
        if cached:
            import json
            return json.loads(cached)

        try:
            # Mock data - Autoscale focuses on higher APY optimized pools

            # Add common pairs with EGLD first
            common_pairs = [
                {
                    "address": "erd1autoscale000001",
                    "firstTokenID": "EGLD-000000",
                    "secondTokenID": "USDC-c76f1f",
                    "firstTokenPriceUSD": "62.45",
                    "secondTokenPriceUSD": "1.00",
                    "totalValueLockedUSD": "750000",  # Higher TVL for Autoscale
                    "volumeUSD24h": "75000",
                    "estimated_apy": 22.5,  # Higher APY due to concentrated liquidity
                    "fee_tier": 0.003,
                    "dynamic_fee_enabled": True,
                    "concentrated_liquidity": True,
                    "dex": "Autoscale"
                },
                {
                    "address": "erd1autoscale000002",
                    "firstTokenID": "EGLD-000000",
                    "secondTokenID": "MEX-455c57",
                    "firstTokenPriceUSD": "62.45",
                    "secondTokenPriceUSD": "0.000034",
                    "totalValueLockedUSD": "650000",
                    "volumeUSD24h": "65000",
                    "estimated_apy": 28.0,
                    "fee_tier": 0.003,
                    "dynamic_fee_enabled": True,
                    "concentrated_liquidity": True,
                    "dex": "Autoscale"
                },
                {
                    "address": "erd1autoscale000003",
                    "firstTokenID": "WEGLD-bd4d79",
                    "secondTokenID": "USDC-c76f1f",
                    "firstTokenPriceUSD": "62.45",
                    "secondTokenPriceUSD": "1.00",
                    "totalValueLockedUSD": "800000",
                    "volumeUSD24h": "80000",
                    "estimated_apy": 25.0,
                    "fee_tier": 0.003,
                    "dynamic_fee_enabled": True,
                    "concentrated_liquidity": True,
                    "dex": "Autoscale"
                }
            ]

            # Add additional optimized pools
            additional_pairs = [
                {
                    "address": f"erd1autoscale{i:06d}",
                    "firstTokenID": "WEGLD-bd4d79",
                    "secondTokenID": "MEX-455c57",
                    "firstTokenPriceUSD": "62.45",
                    "secondTokenPriceUSD": "0.000034",
                    "totalValueLockedUSD": str(500000 + (i * 50000)),
                    "volumeUSD24h": str(50000 + (i * 5000)),
                    "estimated_apy": 15 + (i * 3),
                    "fee_tier": 0.003,
                    "dynamic_fee_enabled": True,
                    "concentrated_liquidity": True,
                    "dex": "Autoscale"
                }
                for i in range(4, min(limit, 15))
            ]

            mock_pairs = common_pairs + additional_pairs

            # Cache for 2 minutes
            import json
            await cache_manager.set(cache_key, json.dumps(mock_pairs), ttl=120)

            logger.info("Autoscale pairs fetched", count=len(mock_pairs))
            return mock_pairs

        except Exception as e:
            logger.error("Get Autoscale pairs failed", error=str(e))
            return []

    async def get_optimized_pools(self, min_apy: Decimal = Decimal("10")) -> List[Dict]:
        """
        Get optimized liquidity pools above minimum APY.

        Args:
            min_apy: Minimum APY threshold

        Returns:
            List of high-yield pools with optimization data
        """
        try:
            all_pairs = await self.get_all_pairs(limit=100)

            # Filter by APY and sort
            optimized_pools = [
                pair for pair in all_pairs
                if pair.get("estimated_apy", 0) >= float(min_apy)
            ]

            # Sort by APY descending
            optimized_pools.sort(key=lambda x: x.get("estimated_apy", 0), reverse=True)

            logger.info("Autoscale optimized pools",
                       count=len(optimized_pools),
                       min_apy=float(min_apy))

            return optimized_pools

        except Exception as e:
            logger.error("Get Autoscale optimized pools failed", error=str(e))
            return []

    async def estimate_liquidity_apy(
        self,
        token_a: str,
        token_b: str,
        amount_a: Decimal,
        amount_b: Decimal
    ) -> Dict:
        """
        Estimate APY for liquidity provision.

        Args:
            token_a: First token ID
            token_b: Second token ID
            amount_a: Amount of token A
            amount_b: Amount of token B

        Returns:
            APY estimation with breakdown
        """
        try:
            pair_data = await self.get_pair_data(token_a, token_b)

            if not pair_data:
                return {
                    "estimated_apy": 0,
                    "trading_fee_apy": 0,
                    "rewards_apy": 0,
                    "error": "Pair not found"
                }

            # Calculate share of pool
            tvl = Decimal(str(pair_data.get("totalValueLockedUSD", 1)))
            volume_24h = Decimal(str(pair_data.get("volumeUSD24h", 0)))
            total_value = amount_a + amount_b  # Simplified, should use USD values

            pool_share = total_value / tvl if tvl > 0 else Decimal("0")

            # Trading fee APY
            daily_fees = volume_24h * Decimal("0.003")  # 0.3% fee
            annual_fees = daily_fees * 365
            fee_apy = (annual_fees / tvl) * 100 if tvl > 0 else Decimal("0")

            # Additional rewards (Autoscale typically adds incentives)
            rewards_apy = fee_apy * Decimal("0.2")  # 20% bonus from rewards

            total_apy = fee_apy + rewards_apy

            logger.info("Autoscale APY estimation",
                       pair=f"{token_a}/{token_b}",
                       total_apy=float(total_apy),
                       fee_apy=float(fee_apy),
                       rewards_apy=float(rewards_apy))

            return {
                "estimated_apy": float(total_apy),
                "trading_fee_apy": float(fee_apy),
                "rewards_apy": float(rewards_apy),
                "pool_share": float(pool_share),
                "concentrated_liquidity": pair_data.get("concentrated_liquidity", False),
                "dynamic_fees": pair_data.get("dynamic_fee_enabled", False)
            }

        except Exception as e:
            logger.error("Autoscale APY estimation failed", error=str(e))
            return {
                "estimated_apy": 0,
                "error": str(e)
            }

    async def estimate_swap_output(
        self,
        token_in: str,
        token_out: str,
        amount_in: Decimal,
        slippage_tolerance: Decimal = Decimal("0.5")
    ) -> tuple[Decimal, Decimal]:
        """
        Estimate swap output amount.

        Args:
            token_in: Input token
            token_out: Output token
            amount_in: Input amount
            slippage_tolerance: Slippage tolerance percentage

        Returns:
            Tuple of (expected_output, min_output_with_slippage)
        """
        try:
            pair_data = await self.get_pair_data(token_in, token_out)

            if not pair_data:
                raise Exception(f"Pair not found: {token_in}/{token_out}")

            # Calculate expected output
            if pair_data["firstTokenID"] == token_in:
                price_ratio = Decimal(str(pair_data["firstTokenPriceUSD"])) / \
                             Decimal(str(pair_data["secondTokenPriceUSD"]))
            else:
                price_ratio = Decimal(str(pair_data["secondTokenPriceUSD"])) / \
                             Decimal(str(pair_data["firstTokenPriceUSD"]))

            expected_output = amount_in * price_ratio

            # Apply slippage (Autoscale has better slippage due to concentrated liquidity)
            effective_slippage = slippage_tolerance * Decimal("0.8")  # 20% better
            slippage_multiplier = Decimal("1") - (effective_slippage / Decimal("100"))
            min_output = expected_output * slippage_multiplier

            logger.info("Autoscale swap estimation",
                       token_in=token_in,
                       token_out=token_out,
                       amount_in=float(amount_in),
                       expected_output=float(expected_output),
                       min_output=float(min_output),
                       concentrated_liquidity=True)

            return expected_output, min_output

        except Exception as e:
            logger.error("Autoscale estimate swap failed", error=str(e))
            raise


# Global service instance
autoscale_service = AutoscaleService()
