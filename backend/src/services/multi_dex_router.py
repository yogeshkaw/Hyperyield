"""Multi-DEX Router for optimal trade routing across xExchange, JewelSwap, and Autoscale."""
from typing import Dict, List, Optional, Tuple
from decimal import Decimal
from datetime import datetime
import structlog

from src.services.xexchange_service import xexchange_service
from src.services.jewelswap_service import jewelswap_service
from src.services.autoscale_service import autoscale_service
from src.services.cache import cache_manager

logger = structlog.get_logger()


class MultiDEXRouter:
    """
    Multi-DEX router for finding optimal trading routes.

    Supports:
    - xExchange (largest liquidity, established tokens)
    - JewelSwap (emerging tokens, meme coins)
    - Autoscale (yield optimization, concentrated liquidity)

    Features:
    - Best price discovery across DEXes
    - Multi-hop routing
    - Cross-DEX arbitrage detection
    - Liquidity aggregation
    """

    def __init__(self):
        self.dexes = {
            "xExchange": xexchange_service,
            "JewelSwap": jewelswap_service,
            "Autoscale": autoscale_service
        }

    async def get_best_price(
        self,
        token_in: str,
        token_out: str,
        amount_in: Decimal
    ) -> Dict:
        """
        Find best price across all DEXes.

        Args:
            token_in: Input token ID
            token_out: Output token ID
            amount_in: Input amount

        Returns:
            Best route with DEX, price, and output amount
        """
        try:
            routes = []

            # Query all DEXes in parallel
            for dex_name, dex_service in self.dexes.items():
                try:
                    expected_output, min_output = await dex_service.estimate_swap_output(
                        token_in,
                        token_out,
                        amount_in
                    )

                    if expected_output > 0:
                        price = expected_output / amount_in
                        routes.append({
                            "dex": dex_name,
                            "token_in": token_in,
                            "token_out": token_out,
                            "amount_in": float(amount_in),
                            "expected_output": float(expected_output),
                            "min_output": float(min_output),
                            "price": float(price),
                            "rate": float(expected_output / amount_in)
                        })

                except Exception as e:
                    logger.debug(f"{dex_name} quote failed", error=str(e))
                    continue

            if not routes:
                logger.warning("No routes found", token_in=token_in, token_out=token_out)
                return {
                    "found": False,
                    "error": "No routes available"
                }

            # Sort by output amount (highest first)
            routes.sort(key=lambda x: x["expected_output"], reverse=True)
            best_route = routes[0]

            logger.info("Best price found",
                       dex=best_route["dex"],
                       token_in=token_in,
                       token_out=token_out,
                       output=best_route["expected_output"])

            return {
                "found": True,
                "best_route": best_route,
                "alternative_routes": routes[1:],
                "price_improvement": self._calculate_improvement(routes) if len(routes) > 1 else 0,
                "timestamp": datetime.utcnow().isoformat()
            }

        except Exception as e:
            logger.error("Get best price failed", error=str(e))
            return {
                "found": False,
                "error": str(e)
            }

    def _calculate_improvement(self, routes: List[Dict]) -> float:
        """Calculate price improvement of best route vs worst."""
        if len(routes) < 2:
            return 0.0

        best_output = routes[0]["expected_output"]
        worst_output = routes[-1]["expected_output"]

        if worst_output == 0:
            return 0.0

        improvement = ((best_output - worst_output) / worst_output) * 100
        return round(improvement, 2)

    async def find_cross_dex_arbitrage(
        self,
        token_id: str,
        min_profit_percent: Decimal = Decimal("0.5")
    ) -> List[Dict]:
        """
        Find arbitrage opportunities across different DEXes.

        Args:
            token_id: Token to find arbitrage for
            min_profit_percent: Minimum profit threshold

        Returns:
            List of cross-DEX arbitrage opportunities
        """
        try:
            opportunities = []

            # Get prices from all DEXes
            prices = {}
            for dex_name, dex_service in self.dexes.items():
                try:
                    price = await dex_service.get_token_price(token_id)
                    if price and price > 0:
                        prices[dex_name] = price
                except Exception as e:
                    logger.debug(f"{dex_name} price failed", error=str(e))

            if len(prices) < 2:
                return []

            # Find arbitrage opportunities between DEX pairs
            dex_names = list(prices.keys())
            for i in range(len(dex_names)):
                for j in range(i + 1, len(dex_names)):
                    buy_dex = dex_names[i]
                    sell_dex = dex_names[j]

                    buy_price = prices[buy_dex]
                    sell_price = prices[sell_dex]

                    # Calculate profit if we buy on one DEX and sell on another
                    if buy_price < sell_price:
                        profit_percent = ((sell_price - buy_price) / buy_price) * 100

                        if profit_percent >= min_profit_percent:
                            opportunities.append({
                                "token": token_id,
                                "buy_dex": buy_dex,
                                "buy_price": float(buy_price),
                                "sell_dex": sell_dex,
                                "sell_price": float(sell_price),
                                "profit_percent": float(profit_percent),
                                "type": "cross_dex_arbitrage",
                                "estimated_gas_cost": 0.02,  # Higher gas for cross-DEX
                                "complexity": "high",
                                "timestamp": datetime.utcnow().isoformat()
                            })

                    # Check reverse direction
                    elif sell_price < buy_price:
                        profit_percent = ((buy_price - sell_price) / sell_price) * 100

                        if profit_percent >= min_profit_percent:
                            opportunities.append({
                                "token": token_id,
                                "buy_dex": sell_dex,
                                "buy_price": float(sell_price),
                                "sell_dex": buy_dex,
                                "sell_price": float(buy_price),
                                "profit_percent": float(profit_percent),
                                "type": "cross_dex_arbitrage",
                                "estimated_gas_cost": 0.02,
                                "complexity": "high",
                                "timestamp": datetime.utcnow().isoformat()
                            })

            # Sort by profit
            opportunities.sort(key=lambda x: x["profit_percent"], reverse=True)

            logger.info("Cross-DEX arbitrage scan",
                       token=token_id,
                       opportunities=len(opportunities),
                       best_profit=opportunities[0]["profit_percent"] if opportunities else 0)

            return opportunities

        except Exception as e:
            logger.error("Cross-DEX arbitrage scan failed", error=str(e))
            return []

    async def aggregate_liquidity(
        self,
        token_a: str,
        token_b: str
    ) -> Dict:
        """
        Aggregate liquidity information across all DEXes.

        Args:
            token_a: First token ID
            token_b: Second token ID

        Returns:
            Aggregated liquidity data
        """
        try:
            total_tvl = Decimal("0")
            total_volume_24h = Decimal("0")
            dex_breakdown = []

            for dex_name, dex_service in self.dexes.items():
                try:
                    pair_data = await dex_service.get_pair_data(token_a, token_b)

                    if pair_data:
                        tvl = Decimal(str(pair_data.get("totalValueLockedUSD", 0)))
                        volume = Decimal(str(pair_data.get("volumeUSD24h", 0)))

                        total_tvl += tvl
                        total_volume_24h += volume

                        dex_breakdown.append({
                            "dex": dex_name,
                            "pair_address": pair_data.get("address"),
                            "tvl_usd": float(tvl),
                            "volume_24h_usd": float(volume),
                            "market_share": 0  # Calculate after totals
                        })

                except Exception as e:
                    logger.debug(f"{dex_name} pair data failed", error=str(e))

            # Calculate market share
            for breakdown in dex_breakdown:
                if total_tvl > 0:
                    breakdown["market_share"] = (breakdown["tvl_usd"] / float(total_tvl)) * 100

            logger.info("Liquidity aggregation",
                       pair=f"{token_a}/{token_b}",
                       total_tvl=float(total_tvl),
                       dexes=len(dex_breakdown))

            return {
                "pair": f"{token_a}/{token_b}",
                "total_tvl_usd": float(total_tvl),
                "total_volume_24h_usd": float(total_volume_24h),
                "dex_count": len(dex_breakdown),
                "dex_breakdown": dex_breakdown,
                "timestamp": datetime.utcnow().isoformat()
            }

        except Exception as e:
            logger.error("Aggregate liquidity failed", error=str(e))
            return {
                "error": str(e)
            }

    async def get_best_yield_opportunity(
        self,
        token_a: str,
        token_b: str,
        amount_a: Decimal,
        amount_b: Decimal
    ) -> Dict:
        """
        Find best yield opportunity across DEXes.

        Args:
            token_a: First token ID
            token_b: Second token ID
            amount_a: Amount of token A
            amount_b: Amount of token B

        Returns:
            Best yield opportunity
        """
        try:
            opportunities = []

            # xExchange - standard pools
            try:
                xex_pairs = await xexchange_service.get_all_pairs(limit=50)
                for pair in xex_pairs:
                    if (pair.get("firstTokenID") == token_a and pair.get("secondTokenID") == token_b) or \
                       (pair.get("firstTokenID") == token_b and pair.get("secondTokenID") == token_a):

                        tvl = Decimal(str(pair.get("totalValueLockedUSD", 1)))
                        volume = Decimal(str(pair.get("volumeUSD24h", 0)))

                        if tvl > 0:
                            daily_fees = volume * Decimal("0.003")
                            apy = ((daily_fees * 365) / tvl) * 100

                            opportunities.append({
                                "dex": "xExchange",
                                "pair_address": pair["address"],
                                "estimated_apy": float(apy),
                                "tvl_usd": float(tvl),
                                "volume_24h_usd": float(volume),
                                "features": ["standard_pool", "high_liquidity"]
                            })
            except Exception as e:
                logger.debug("xExchange yield query failed", error=str(e))

            # Autoscale - optimized pools
            try:
                autoscale_apy = await autoscale_service.estimate_liquidity_apy(
                    token_a, token_b, amount_a, amount_b
                )

                if autoscale_apy.get("estimated_apy", 0) > 0:
                    pair_data = await autoscale_service.get_pair_data(token_a, token_b)
                    if pair_data:
                        opportunities.append({
                            "dex": "Autoscale",
                            "pair_address": pair_data["address"],
                            "estimated_apy": autoscale_apy["estimated_apy"],
                            "tvl_usd": float(pair_data.get("totalValueLockedUSD", 0)),
                            "volume_24h_usd": float(pair_data.get("volumeUSD24h", 0)),
                            "features": ["concentrated_liquidity", "dynamic_fees", "rewards"]
                        })
            except Exception as e:
                logger.debug("Autoscale yield query failed", error=str(e))

            if not opportunities:
                return {
                    "found": False,
                    "error": "No yield opportunities found"
                }

            # Sort by APY
            opportunities.sort(key=lambda x: x["estimated_apy"], reverse=True)
            best_opportunity = opportunities[0]

            logger.info("Best yield found",
                       dex=best_opportunity["dex"],
                       apy=best_opportunity["estimated_apy"])

            return {
                "found": True,
                "best_opportunity": best_opportunity,
                "alternative_opportunities": opportunities[1:],
                "timestamp": datetime.utcnow().isoformat()
            }

        except Exception as e:
            logger.error("Get best yield failed", error=str(e))
            return {
                "found": False,
                "error": str(e)
            }

    async def get_market_overview(self) -> Dict:
        """
        Get comprehensive market overview across all DEXes.

        Returns:
            Aggregated market data
        """
        try:
            overview = {
                "total_tvl_usd": 0,
                "total_volume_24h_usd": 0,
                "dex_breakdown": [],
                "timestamp": datetime.utcnow().isoformat()
            }

            # xExchange
            try:
                xex_overview = await xexchange_service.get_market_overview()
                overview["total_tvl_usd"] += xex_overview.get("total_tvl_usd", 0)
                overview["total_volume_24h_usd"] += xex_overview.get("total_volume_24h_usd", 0)
                overview["dex_breakdown"].append({
                    "dex": "xExchange",
                    "tvl_usd": xex_overview.get("total_tvl_usd", 0),
                    "volume_24h_usd": xex_overview.get("total_volume_24h_usd", 0),
                    "active_pairs": xex_overview.get("active_pairs", 0)
                })
            except Exception as e:
                logger.debug("xExchange overview failed", error=str(e))

            # JewelSwap (estimated)
            try:
                jewelswap_pairs = await jewelswap_service.get_all_pairs(limit=100)
                js_tvl = sum(float(p.get("totalValueLockedUSD", 0)) for p in jewelswap_pairs)
                js_volume = sum(float(p.get("volumeUSD24h", 0)) for p in jewelswap_pairs)

                overview["total_tvl_usd"] += js_tvl
                overview["total_volume_24h_usd"] += js_volume
                overview["dex_breakdown"].append({
                    "dex": "JewelSwap",
                    "tvl_usd": js_tvl,
                    "volume_24h_usd": js_volume,
                    "active_pairs": len(jewelswap_pairs)
                })
            except Exception as e:
                logger.debug("JewelSwap overview failed", error=str(e))

            # Autoscale (estimated)
            try:
                autoscale_pairs = await autoscale_service.get_all_pairs(limit=100)
                as_tvl = sum(float(p.get("totalValueLockedUSD", 0)) for p in autoscale_pairs)
                as_volume = sum(float(p.get("volumeUSD24h", 0)) for p in autoscale_pairs)

                overview["total_tvl_usd"] += as_tvl
                overview["total_volume_24h_usd"] += as_volume
                overview["dex_breakdown"].append({
                    "dex": "Autoscale",
                    "tvl_usd": as_tvl,
                    "volume_24h_usd": as_volume,
                    "active_pairs": len(autoscale_pairs)
                })
            except Exception as e:
                logger.debug("Autoscale overview failed", error=str(e))

            logger.info("Multi-DEX market overview",
                       total_tvl=overview["total_tvl_usd"],
                       total_volume=overview["total_volume_24h_usd"],
                       dex_count=len(overview["dex_breakdown"]))

            return overview

        except Exception as e:
            logger.error("Market overview failed", error=str(e))
            return {
                "error": str(e)
            }


# Global router instance
multi_dex_router = MultiDEXRouter()
