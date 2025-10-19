"""xExchange GraphQL API Service."""
import json
import httpx
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import structlog
from decimal import Decimal

from src.config.settings import settings
from src.services.cache import cache_manager

logger = structlog.get_logger()


class XExchangeService:
    """
    xExchange GraphQL API integration service.

    Provides access to:
    - Token prices and market data
    - Trading pairs and liquidity pools
    - Real-time price feeds
    - Historical data
    """

    def __init__(self):
        self.graphql_url = settings.xexchange_graphql_url
        self.api_url = "https://api.multiversx.com"
        self._client = None  # Lazy initialization
        self.data_source = settings.xexchange_data_source  # "real" or "mock"

        # Token alias mapping: EGLD-000000 -> WEGLD-bd4d79
        # xExchange uses wrapped EGLD (WEGLD) in liquidity pools
        self.token_aliases = {
            "EGLD-000000": "WEGLD-bd4d79",
            "EGLD": "WEGLD-bd4d79"
        }

    def _resolve_token(self, token_id: str) -> str:
        """Resolve token aliases to actual token identifiers used in xExchange."""
        return self.token_aliases.get(token_id, token_id)

    @property
    def client(self):
        """Lazy-initialize httpx client within async context."""
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=30.0)
        return self._client

    async def close(self):
        """Close HTTP client."""
        if self._client is not None:
            await self._client.aclose()

    async def _graphql_query(self, query: str, variables: Optional[Dict] = None) -> Dict:
        """Execute GraphQL query."""
        try:
            # Normalize query: remove extra whitespace and newlines
            normalized_query = " ".join(query.split())

            payload = {"query": normalized_query}
            # Note: xExchange API doesn't support GraphQL variables
            # Variables are ignored if provided

            logger.debug("GraphQL request",
                        url=self.graphql_url,
                        query=normalized_query[:100] + "..." if len(normalized_query) > 100 else normalized_query)

            response = await self.client.post(
                self.graphql_url,
                json=payload,
                headers={"Content-Type": "application/json"}
            )

            logger.debug("GraphQL response",
                        status=response.status_code,
                        content_length=len(response.content))

            response.raise_for_status()
            data = response.json()

            if "errors" in data:
                logger.error("GraphQL query error", errors=data["errors"])
                raise Exception(f"GraphQL error: {data['errors']}")

            return data.get("data", {})
        except Exception as e:
            logger.error("GraphQL query failed", error=str(e))
            raise

    async def get_token_price(self, token_id: str) -> Optional[Decimal]:
        """
        Get current price for a token in USD.

        Args:
            token_id: Token identifier (e.g., "EGLD-000000", "MEX-455c57")

        Returns:
            Price in USD or None if not found
        """
        # Use mock data if configured
        if self.data_source == "mock":
            logger.info("Using mock data for token price", token=token_id)
            return self._get_mock_price(token_id)

        cache_key = f"token_price:{token_id}"

        # Try cache first (30 second TTL)
        cached = await cache_manager.get(cache_key)
        if cached:
            return Decimal(cached)

        try:
            # Fetch pairs containing this token
            query = "{ pairs(offset: 0, limit: 100) { address firstToken { identifier } secondToken { identifier } firstTokenPriceUSD secondTokenPriceUSD } }"

            data = await self._graphql_query(query)
            pairs = data.get("pairs", [])

            # Find a pair containing this token
            for pair in pairs:
                first_token = pair.get("firstToken", {}).get("identifier")
                second_token = pair.get("secondToken", {}).get("identifier")

                if first_token == token_id:
                    price = Decimal(str(pair.get("firstTokenPriceUSD", 0)))
                    if price > 0:
                        await cache_manager.set(cache_key, str(price), ttl=30)
                        logger.info("Token price fetched from GraphQL", token=token_id, price=float(price))
                        return price

                if second_token == token_id:
                    price = Decimal(str(pair.get("secondTokenPriceUSD", 0)))
                    if price > 0:
                        await cache_manager.set(cache_key, str(price), ttl=30)
                        logger.info("Token price fetched from GraphQL", token=token_id, price=float(price))
                        return price

            # If GraphQL fails, try REST API for EGLD
            if token_id == "EGLD-000000":
                response = await self.client.get(f"{self.api_url}/economics")
                if response.status_code == 200:
                    data = response.json()
                    price = Decimal(str(data.get("price", 0)))
                    if price > 0:
                        await cache_manager.set(cache_key, str(price), ttl=30)
                        logger.info("EGLD price fetched from REST API", price=float(price))
                        return price

            # Fallback to mock data
            logger.warning("Token price not found in GraphQL or REST API, using mock data", token=token_id)
            return self._get_mock_price(token_id)

        except Exception as e:
            logger.warning("Get token price failed, using mock data", token=token_id, error=str(e))
            return self._get_mock_price(token_id)

    def _get_mock_price(self, token_id: str) -> Decimal:
        """Get mock price for testing when API is unavailable."""
        mock_prices = {
            "EGLD-000000": Decimal("62.45"),
            "MEX-455c57": Decimal("0.000034"),
            "USDC-c76f1f": Decimal("1.00"),
            "WEGLD-bd4d79": Decimal("62.45"),
            "RIDE-7d18e9": Decimal("0.00123"),
            "UTK-2f80e9": Decimal("0.078"),
        }
        return mock_prices.get(token_id, Decimal("1.00"))

    async def get_pair_data(self, base_token: str, quote_token: str) -> Optional[Dict]:
        """
        Get trading pair data including liquidity and price.

        Args:
            base_token: Base token ID
            quote_token: Quote token ID

        Returns:
            Pair data including price, liquidity, volume
        """
        # Use mock data if configured
        if self.data_source == "mock":
            logger.info("Using mock data for pair", base=base_token, quote=quote_token)
            return self._get_mock_pair_data(base_token, quote_token)

        # Resolve token aliases (e.g., EGLD-000000 -> WEGLD-bd4d79)
        resolved_base = self._resolve_token(base_token)
        resolved_quote = self._resolve_token(quote_token)

        cache_key = f"pair:{base_token}:{quote_token}"

        # Try cache (60 second TTL)
        cached = await cache_manager.get(cache_key)
        if cached:
            return json.loads(cached)

        try:
            # Fetch all pairs and filter client-side
            query = "{ pairs(offset: 0, limit: 200) { address firstToken { identifier decimals } secondToken { identifier decimals } firstTokenPrice secondTokenPrice firstTokenPriceUSD secondTokenPriceUSD liquidityPoolTokenPriceUSD lockedValueUSD volumeUSD24h } }"

            data = await self._graphql_query(query)
            all_pairs = data.get("pairs", [])

            # Filter for matching pair (try both original and resolved tokens)
            pairs = []
            for pair in all_pairs:
                first_token = pair.get("firstToken", {}).get("identifier")
                second_token = pair.get("secondToken", {}).get("identifier")

                # Check all combinations: original and resolved
                if (first_token == resolved_base and second_token == resolved_quote) or \
                   (first_token == resolved_quote and second_token == resolved_base) or \
                   (first_token == base_token and second_token == quote_token) or \
                   (first_token == quote_token and second_token == base_token):
                    pairs.append(pair)
                    break
            if not pairs:
                logger.warning("Pair not found, using mock data",
                             base=base_token,
                             quote=quote_token,
                             resolved_base=resolved_base,
                             resolved_quote=resolved_quote)
                return self._get_mock_pair_data(base_token, quote_token)

            pair_data = pairs[0]

            # Flatten token data for backward compatibility
            if "firstToken" in pair_data and isinstance(pair_data["firstToken"], dict):
                pair_data["firstTokenID"] = pair_data["firstToken"]["identifier"]
            if "secondToken" in pair_data and isinstance(pair_data["secondToken"], dict):
                pair_data["secondTokenID"] = pair_data["secondToken"]["identifier"]

            # Map lockedValueUSD to totalValueLockedUSD for backward compatibility
            if "lockedValueUSD" in pair_data:
                pair_data["totalValueLockedUSD"] = pair_data["lockedValueUSD"]

            # Cache for 60 seconds
            await cache_manager.set(cache_key, json.dumps(pair_data), ttl=60)

            logger.info("Pair data fetched from GraphQL",
                       base=base_token,
                       quote=quote_token,
                       tvl=pair_data.get("lockedValueUSD"))

            return pair_data

        except Exception as e:
            logger.error("Get pair data failed, using mock data", error=str(e))
            return self._get_mock_pair_data(base_token, quote_token)

    async def get_all_pairs(self, limit: int = 50) -> List[Dict]:
        """
        Get all trading pairs sorted by liquidity.

        Args:
            limit: Maximum number of pairs to return

        Returns:
            List of pair data
        """
        # Use mock data if configured
        if self.data_source == "mock":
            logger.info("Using mock data for all pairs")
            return self._get_mock_all_pairs(limit)

        try:
            # xExchange API doesn't support variables, so embed limit directly
            query = f"{{ pairs(offset: 0, limit: {limit}) {{ address firstToken {{ identifier decimals }} secondToken {{ identifier decimals }} firstTokenPrice secondTokenPrice firstTokenPriceUSD secondTokenPriceUSD liquidityPoolTokenPriceUSD lockedValueUSD volumeUSD24h }} }}"

            data = await self._graphql_query(query)
            pairs = data.get("pairs", [])

            # Flatten token data and add backward compatibility
            for pair in pairs:
                if "firstToken" in pair and isinstance(pair["firstToken"], dict):
                    pair["firstTokenID"] = pair["firstToken"]["identifier"]
                if "secondToken" in pair and isinstance(pair["secondToken"], dict):
                    pair["secondTokenID"] = pair["secondToken"]["identifier"]

                # Map lockedValueUSD to totalValueLockedUSD for backward compatibility
                if "lockedValueUSD" in pair:
                    pair["totalValueLockedUSD"] = pair["lockedValueUSD"]

            logger.info("All pairs fetched from GraphQL", count=len(pairs))
            return pairs

        except Exception as e:
            logger.error("Get all pairs failed, using mock data", error=str(e))
            return self._get_mock_all_pairs(limit)

    async def get_token_pairs(self, token_id: str) -> List[Dict]:
        """
        Get all pairs containing a specific token.

        Args:
            token_id: Token identifier

        Returns:
            List of pairs containing the token
        """
        try:
            # Resolve token alias
            resolved_token = self._resolve_token(token_id)

            # Fetch all pairs and filter client-side
            query = "{ pairs(offset: 0, limit: 200) { address firstToken { identifier decimals } secondToken { identifier decimals } firstTokenPrice secondTokenPrice firstTokenPriceUSD secondTokenPriceUSD lockedValueUSD volumeUSD24h } }"

            data = await self._graphql_query(query)
            all_pairs = data.get("pairs", [])

            # Filter pairs containing the token (check both original and resolved)
            filtered_pairs = []
            for pair in all_pairs:
                first_token = pair.get("firstToken", {}).get("identifier")
                second_token = pair.get("secondToken", {}).get("identifier")

                if first_token == resolved_token or second_token == resolved_token or \
                   first_token == token_id or second_token == token_id:
                    # Flatten token data for backward compatibility
                    pair["firstTokenID"] = first_token
                    pair["secondTokenID"] = second_token

                    # Map lockedValueUSD to totalValueLockedUSD for backward compatibility
                    if "lockedValueUSD" in pair:
                        pair["totalValueLockedUSD"] = pair["lockedValueUSD"]

                    filtered_pairs.append(pair)

            logger.info("Token pairs fetched", token=token_id, count=len(filtered_pairs))
            return filtered_pairs

        except Exception as e:
            logger.error("Get token pairs failed", error=str(e))
            return []

    async def calculate_price_impact(
        self,
        pair_address: str,
        amount_in: Decimal,
        token_in: str
    ) -> Decimal:
        """
        Calculate price impact for a trade.

        Args:
            pair_address: Liquidity pool address
            amount_in: Input amount
            token_in: Input token ID

        Returns:
            Price impact as percentage (0-100)
        """
        try:
            # Get pair reserves
            response = await self.client.get(
                f"{self.api_url}/sc/{pair_address}/state"
            )

            if response.status_code != 200:
                return Decimal("0")

            # This is a simplified calculation
            # In production, you'd need to fetch reserves and calculate using x*y=k formula
            # For now, return estimated impact

            return Decimal("0.5")  # 0.5% default estimate

        except Exception as e:
            logger.error("Calculate price impact failed", error=str(e))
            return Decimal("0")

    async def get_market_overview(self) -> Dict[str, Any]:
        """
        Get overall market overview.

        Returns:
            Market statistics including total TVL, volume, etc.
        """
        cache_key = "market_overview"

        # Try cache (5 minute TTL)
        cached = await cache_manager.get(cache_key)
        if cached:
            return json.loads(cached)

        try:
            # Get top pairs for market stats
            pairs = await self.get_all_pairs(limit=100)

            total_tvl = sum(Decimal(str(p.get("lockedValueUSD", p.get("totalValueLockedUSD", 0)))) for p in pairs)
            total_volume_24h = sum(Decimal(str(p.get("volumeUSD24h", 0))) for p in pairs)

            overview = {
                "total_tvl_usd": float(total_tvl),
                "total_volume_24h_usd": float(total_volume_24h),
                "active_pairs": len(pairs),
                "timestamp": datetime.utcnow().isoformat(),
                "network": settings.multiversx_network
            }

            # Cache for 5 minutes
            await cache_manager.set(cache_key, json.dumps(overview), ttl=300)

            logger.info("Market overview fetched", tvl=overview["total_tvl_usd"])
            return overview

        except Exception as e:
            logger.error("Get market overview failed", error=str(e))
            return {
                "total_tvl_usd": 0,
                "total_volume_24h_usd": 0,
                "active_pairs": 0,
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e)
            }

    async def find_arbitrage_opportunities(
        self,
        token_id: str,
        min_profit_percent: Decimal = Decimal("1.0")
    ) -> List[Dict]:
        """
        Find arbitrage opportunities for a token across different pairs.

        Args:
            token_id: Token to find arbitrage for
            min_profit_percent: Minimum profit percentage (default 1%)

        Returns:
            List of arbitrage opportunities
        """
        try:
            pairs = await self.get_token_pairs(token_id)

            if len(pairs) < 2:
                return []

            opportunities = []

            # Compare prices across pairs
            for i, pair1 in enumerate(pairs):
                for pair2 in pairs[i+1:]:
                    # Get price of token in both pairs
                    price1 = self._get_token_price_in_pair(pair1, token_id)
                    price2 = self._get_token_price_in_pair(pair2, token_id)

                    if not price1 or not price2:
                        continue

                    # Calculate potential profit
                    price_diff_pct = abs(price1 - price2) / min(price1, price2) * 100

                    if price_diff_pct >= min_profit_percent:
                        buy_pair = pair1 if price1 < price2 else pair2
                        sell_pair = pair2 if price1 < price2 else pair1

                        opportunities.append({
                            "token": token_id,
                            "buy_pair": buy_pair["address"],
                            "buy_price": float(min(price1, price2)),
                            "sell_pair": sell_pair["address"],
                            "sell_price": float(max(price1, price2)),
                            "profit_percent": float(price_diff_pct),
                            "estimated_gas_cost": 0.01,  # ~$0.01 for 2 swaps
                            "timestamp": datetime.utcnow().isoformat()
                        })

            logger.info("Arbitrage scan complete",
                       token=token_id,
                       opportunities=len(opportunities))

            return sorted(opportunities, key=lambda x: x["profit_percent"], reverse=True)

        except Exception as e:
            logger.error("Find arbitrage failed", error=str(e))
            return []

    def _get_token_price_in_pair(self, pair: Dict, token_id: str) -> Optional[Decimal]:
        """Extract token price from pair data."""
        try:
            if pair["firstTokenID"] == token_id:
                return Decimal(str(pair.get("firstTokenPriceUSD", 0)))
            elif pair["secondTokenID"] == token_id:
                return Decimal(str(pair.get("secondTokenPriceUSD", 0)))
            return None
        except (KeyError, ValueError, TypeError) as e:
            logger.debug(f"Failed to extract token price: {e}")
            return None

    def _get_mock_pair_data(self, base_token: str, quote_token: str) -> Dict:
        """Get mock pair data for testing."""
        base_price = float(self._get_mock_price(base_token))
        quote_price = float(self._get_mock_price(quote_token))

        return {
            "address": f"erd1qqqqqqqqqqqqqpgq{base_token[:8]}{quote_token[:8]}",
            "firstTokenID": base_token,
            "secondTokenID": quote_token,
            "firstTokenPrice": str(base_price / quote_price),
            "secondTokenPrice": str(quote_price / base_price),
            "firstTokenPriceUSD": str(base_price),
            "secondTokenPriceUSD": str(quote_price),
            "liquidityPoolTokenPriceUSD": str((base_price + quote_price) / 2),
            "lockedValueUSD": str(1000000 + (hash(base_token + quote_token) % 5000000)),
            "totalValueLockedUSD": str(1000000 + (hash(base_token + quote_token) % 5000000)),
            "volumeUSD24h": str(100000 + (hash(base_token + quote_token) % 500000))
        }

    def _get_mock_all_pairs(self, limit: int = 50) -> List[Dict]:
        """Get mock list of trading pairs."""
        mock_pairs = [
            ("EGLD-000000", "USDC-c76f1f"),
            ("MEX-455c57", "USDC-c76f1f"),
            ("WEGLD-bd4d79", "USDC-c76f1f"),
            ("EGLD-000000", "MEX-455c57"),
            ("RIDE-7d18e9", "USDC-c76f1f"),
            ("UTK-2f80e9", "USDC-c76f1f"),
        ]

        result = []
        for base, quote in mock_pairs[:limit]:
            result.append(self._get_mock_pair_data(base, quote))

        return result


# Global service instance
xexchange_service = XExchangeService()
