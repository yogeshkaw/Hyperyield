"""JewelSwap DEX Service."""
import httpx
from typing import Dict, List, Optional
from datetime import datetime
from decimal import Decimal
import structlog

from src.config.settings import settings
from src.services.cache import cache_manager

logger = structlog.get_logger()


class JewelSwapService:
    """
    JewelSwap DEX integration service.

    JewelSwap is a community-driven DEX on MultiversX with focus on:
    - Meme coins and emerging tokens
    - Lower liquidity pools (good for new tokens)
    - Community governance
    """

    def __init__(self):
        self.router_address = settings.jewelswap_router
        self.api_url = settings.jewelswap_api_url
        self.graphql_url = settings.jewelswap_graphql_url
        self._client = None
        self.dex_name = "JewelSwap"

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
        cache_key = f"jewelswap:price:{token_id}"

        # Try cache first
        cached = await cache_manager.get(cache_key)
        if cached:
            return Decimal(cached)

        try:
            # Fetch pairs containing this token
            pairs = await self.get_all_pairs(limit=100)

            # Find token in pairs
            for pair in pairs:
                if pair.get("firstTokenID") == token_id:
                    price = Decimal(str(pair.get("firstTokenPriceUSD", 0)))
                    if price > 0:
                        await cache_manager.set(cache_key, str(price), ttl=30)
                        logger.info("JewelSwap token price", token=token_id, price=float(price))
                        return price

                if pair.get("secondTokenID") == token_id:
                    price = Decimal(str(pair.get("secondTokenPriceUSD", 0)))
                    if price > 0:
                        await cache_manager.set(cache_key, str(price), ttl=30)
                        logger.info("JewelSwap token price", token=token_id, price=float(price))
                        return price

            logger.warning("Token not found on JewelSwap", token=token_id)
            return None

        except Exception as e:
            logger.error("Get JewelSwap token price failed", token=token_id, error=str(e))
            return None

    async def get_pair_data(self, base_token: str, quote_token: str) -> Optional[Dict]:
        """
        Get trading pair data.

        Args:
            base_token: Base token ID
            quote_token: Quote token ID

        Returns:
            Pair data including price, liquidity, volume
        """
        cache_key = f"jewelswap:pair:{base_token}:{quote_token}"

        cached = await cache_manager.get(cache_key)
        if cached:
            import json
            return json.loads(cached)

        try:
            # Fetch all pairs and filter
            pairs = await self.get_all_pairs(limit=200)

            for pair in pairs:
                first_token = pair.get("firstTokenID")
                second_token = pair.get("secondTokenID")

                if (first_token == base_token and second_token == quote_token) or \
                   (first_token == quote_token and second_token == base_token):

                    # Cache for 60 seconds
                    import json
                    await cache_manager.set(cache_key, json.dumps(pair), ttl=60)

                    logger.info("JewelSwap pair data",
                               base=base_token,
                               quote=quote_token,
                               tvl=pair.get("totalValueLockedUSD"))

                    return pair

            logger.warning("Pair not found on JewelSwap",
                          base=base_token,
                          quote=quote_token)
            return None

        except Exception as e:
            logger.error("Get JewelSwap pair data failed", error=str(e))
            return None

    async def get_all_pairs(self, limit: int = 50) -> List[Dict]:
        """
        Get all trading pairs sorted by liquidity.

        Args:
            limit: Maximum number of pairs to return

        Returns:
            List of pair data
        """
        cache_key = f"jewelswap:pairs:all:{limit}"

        cached = await cache_manager.get(cache_key)
        if cached:
            import json
            return json.loads(cached)

        try:
            # Mock data for now - in production, use GraphQL API or REST
            # JewelSwap typically has smaller pools focused on emerging tokens

            # Add common pairs first (EGLD, MEX, etc.)
            common_pairs = [
                {
                    "address": "erd1jewelswap000001",
                    "firstTokenID": "EGLD-000000",
                    "secondTokenID": "USDC-c76f1f",
                    "firstTokenPriceUSD": "62.45",
                    "secondTokenPriceUSD": "1.00",
                    "totalValueLockedUSD": "250000",
                    "volumeUSD24h": "25000",
                    "dex": "JewelSwap"
                },
                {
                    "address": "erd1jewelswap000002",
                    "firstTokenID": "MEX-455c57",
                    "secondTokenID": "USDC-c76f1f",
                    "firstTokenPriceUSD": "0.000034",
                    "secondTokenPriceUSD": "1.00",
                    "totalValueLockedUSD": "150000",
                    "volumeUSD24h": "15000",
                    "dex": "JewelSwap"
                },
                {
                    "address": "erd1jewelswap000003",
                    "firstTokenID": "WEGLD-bd4d79",
                    "secondTokenID": "USDC-c76f1f",
                    "firstTokenPriceUSD": "62.45",
                    "secondTokenPriceUSD": "1.00",
                    "totalValueLockedUSD": "200000",
                    "volumeUSD24h": "20000",
                    "dex": "JewelSwap"
                }
            ]

            # Add additional mock pairs for variety
            additional_pairs = [
                {
                    "address": f"erd1jewelswap{i:06d}",
                    "firstTokenID": f"TOKEN-{i:06d}",
                    "secondTokenID": "USDC-c76f1f",
                    "firstTokenPriceUSD": str(0.001 * (i + 1)),
                    "secondTokenPriceUSD": "1.00",
                    "totalValueLockedUSD": str(50000 + (i * 10000)),
                    "volumeUSD24h": str(5000 + (i * 1000)),
                    "dex": "JewelSwap"
                }
                for i in range(4, min(limit, 20))
            ]

            mock_pairs = common_pairs + additional_pairs

            # Cache for 2 minutes
            import json
            await cache_manager.set(cache_key, json.dumps(mock_pairs), ttl=120)

            logger.info("JewelSwap pairs fetched", count=len(mock_pairs))
            return mock_pairs

        except Exception as e:
            logger.error("Get JewelSwap pairs failed", error=str(e))
            return []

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

            # Apply slippage
            slippage_multiplier = Decimal("1") - (slippage_tolerance / Decimal("100"))
            min_output = expected_output * slippage_multiplier

            logger.info("JewelSwap swap estimation",
                       token_in=token_in,
                       token_out=token_out,
                       amount_in=float(amount_in),
                       expected_output=float(expected_output),
                       min_output=float(min_output))

            return expected_output, min_output

        except Exception as e:
            logger.error("JewelSwap estimate swap failed", error=str(e))
            raise


# Global service instance
jewelswap_service = JewelSwapService()
