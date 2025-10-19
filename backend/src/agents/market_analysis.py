"""Market Analysis Agent."""
from typing import Dict, Any, List
from datetime import datetime
from decimal import Decimal
import structlog

from src.agents.state import AgentState
from src.services.xexchange_service import xexchange_service
from src.services.market_monitor import market_monitor
from src.services.multi_dex_router import multi_dex_router

logger = structlog.get_logger()


class MarketAnalysisAgent:
    """
    Market Analysis Agent

    Monitors and analyzes market conditions across MultiversX DeFi protocols.
    Identifies trading opportunities (arbitrage, yield farming, rebalancing).
    Uses real-time data from xExchange.
    """

    def __init__(self):
        self.name = "market_analysis"

    async def analyze(self, state: AgentState) -> AgentState:
        """
        Analyze market conditions and identify opportunities.

        Args:
            state: Current agent state

        Returns:
            Updated state with market analysis and opportunities
        """
        try:
            logger.info("Market analysis started", user_id=state["user_id"])

            # Get real market data
            market_pulse = await market_monitor.get_market_pulse()

            # Analyze market conditions
            market_analysis = {
                "market_state": self._determine_market_state(market_pulse),
                "volatility_index": market_pulse.get("volatility_index", 0),
                "total_tvl_usd": market_pulse.get("total_tvl_usd", 0),
                "total_volume_24h": market_pulse.get("total_volume_24h_usd", 0),
                "market_sentiment": market_pulse.get("market_sentiment", "unknown"),
                "recommended_action": self._get_recommended_action(market_pulse),
                "analyzed_at": datetime.utcnow().isoformat()
            }

            # AI Strategy Recommendation (if in autonomous mode)
            strategy_recommendation = None
            if state.get("autonomy_level") in ["full_auto", "semi_auto"]:
                from src.agents.strategy_selector import strategy_selector

                user_preferences = state.get("user_preferences", {
                    "risk_tolerance": "medium"
                })

                strategy_recommendation = strategy_selector.select_optimal_strategy(
                    market_analysis=market_analysis,
                    user_preferences=user_preferences,
                    current_portfolio=state.get("current_portfolio")
                )

                logger.info(
                    "AI strategy recommendation",
                    recommended=strategy_recommendation["selected_strategy"],
                    confidence=strategy_recommendation["confidence"]
                )

                # Override strategy if full_auto mode
                if state.get("autonomy_level") == "full_auto":
                    state["strategy"] = strategy_recommendation["selected_strategy"]
                    logger.info("Strategy auto-selected", strategy=state["strategy"])

            # Find trading opportunities based on strategy
            strategy = state.get("strategy", "dca")
            opportunities = await self._find_opportunities(strategy, state, market_pulse)

            # Update state
            state["market_analysis"] = market_analysis
            state["opportunities"] = opportunities
            state["strategy_recommendation"] = strategy_recommendation
            state["current_agent"] = self.name

            # Add message
            message_content = f"Market analysis complete. Found {len(opportunities)} opportunities. Market sentiment: {market_analysis['market_sentiment']}"

            if strategy_recommendation:
                message_content += f" | AI recommends: {strategy_recommendation['selected_strategy']} (confidence: {strategy_recommendation['confidence']:.0%})"

            state["messages"].append({
                "from_agent": self.name,
                "timestamp": datetime.utcnow().isoformat(),
                "content": message_content
            })

            logger.info("Market analysis completed",
                       opportunities_count=len(opportunities),
                       sentiment=market_analysis["market_sentiment"],
                       ai_recommendation=strategy_recommendation["selected_strategy"] if strategy_recommendation else None)

            return state

        except Exception as e:
            logger.error("Market analysis failed", error=str(e))
            state["errors"].append({
                "agent": self.name,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            return state

    async def _find_opportunities(
        self,
        strategy: str,
        state: AgentState,
        market_pulse: Dict
    ) -> List[Dict]:
        """Find trading opportunities based on strategy."""
        opportunities = []

        if strategy == "dca":
            opportunities = await self._find_dca_opportunities(state)
        elif strategy == "arbitrage":
            opportunities = await self._find_arbitrage_opportunities(state)
        elif strategy == "yield_optimizer":
            opportunities = await self._find_yield_opportunities(state)
        elif strategy == "grid":
            opportunities = await self._find_grid_opportunities(state, market_pulse)

        return opportunities

    async def _find_dca_opportunities(self, state: AgentState) -> List[Dict]:
        """Find DCA opportunities."""
        try:
            params = state.get("strategy_params", {})
            target_token = params.get("token", "EGLD-000000")
            quote_token = params.get("quote_token", "USDC-c76f1f")

            # Get current price
            pair_data = await xexchange_service.get_pair_data(quote_token, target_token)

            if not pair_data:
                return []

            # Determine if it's time to DCA (simplified logic)
            current_price = Decimal(str(pair_data.get("secondTokenPriceUSD", 0)))

            return [{
                "type": "dca",
                "pair": f"{target_token}/{quote_token}",
                "current_price": float(current_price),
                "pair_address": pair_data["address"],
                "tvl_usd": pair_data.get("totalValueLockedUSD", 0),
                "volume_24h": pair_data.get("volumeUSD24h", 0),
                "confidence": 0.85,
                "rationale": "DCA interval reached, executing scheduled buy"
            }]

        except Exception as e:
            logger.error("Find DCA opportunities failed", error=str(e))
            return []

    async def _find_arbitrage_opportunities(self, state: AgentState) -> List[Dict]:
        """Find arbitrage opportunities (including cross-DEX)."""
        try:
            params = state.get("strategy_params", {})
            tokens = params.get("tokens", ["EGLD-000000", "MEX-455c57"])
            min_profit = Decimal(str(params.get("min_profit_percent", 1.0)))

            all_opportunities = []

            for token in tokens:
                # Single-DEX arbitrage (within xExchange)
                xex_opportunities = await xexchange_service.find_arbitrage_opportunities(
                    token,
                    min_profit
                )

                for opp in xex_opportunities:
                    all_opportunities.append({
                        "type": "arbitrage",
                        **opp,
                        "confidence": 0.9,
                        "rationale": f"xExchange price differential of {opp['profit_percent']:.2f}%"
                    })

                # Cross-DEX arbitrage (across xExchange, JewelSwap, Autoscale)
                cross_dex_opportunities = await multi_dex_router.find_cross_dex_arbitrage(
                    token,
                    min_profit
                )

                for opp in cross_dex_opportunities:
                    all_opportunities.append({
                        "type": "cross_dex_arbitrage",
                        **opp,
                        "confidence": 0.85,  # Slightly lower due to complexity
                        "rationale": f"Cross-DEX opportunity: {opp['profit_percent']:.2f}% profit between {opp['buy_dex']} and {opp['sell_dex']}"
                    })

            # Sort by profit and return top 10
            all_opportunities.sort(key=lambda x: x.get("profit_percent", 0), reverse=True)
            return all_opportunities[:10]

        except Exception as e:
            logger.error("Find arbitrage opportunities failed", error=str(e))
            return []

    async def _find_yield_opportunities(self, state: AgentState) -> List[Dict]:
        """Find yield farming opportunities (multi-DEX)."""
        try:
            opportunities = []

            # xExchange - standard pools
            xex_pairs = await xexchange_service.get_all_pairs(limit=20)
            for pair in xex_pairs:
                tvl = Decimal(str(pair.get("totalValueLockedUSD", 1)))
                volume_24h = Decimal(str(pair.get("volumeUSD24h", 0)))

                if tvl > 0:
                    daily_fees = volume_24h * Decimal("0.003")
                    annual_fees = daily_fees * 365
                    apy = (annual_fees / tvl) * 100

                    if apy > Decimal("10"):
                        opportunities.append({
                            "type": "yield",
                            "dex": "xExchange",
                            "pair": f"{pair['firstTokenID']}/{pair['secondTokenID']}",
                            "pair_address": pair["address"],
                            "estimated_apy": float(apy),
                            "tvl_usd": float(tvl),
                            "volume_24h": float(volume_24h),
                            "confidence": 0.80,
                            "features": ["high_liquidity", "established"],
                            "rationale": f"xExchange: {apy:.1f}% APY from trading fees"
                        })

            # Autoscale - optimized pools with better APY
            from src.services.autoscale_service import autoscale_service
            autoscale_pools = await autoscale_service.get_optimized_pools(min_apy=Decimal("15"))

            for pool in autoscale_pools:
                opportunities.append({
                    "type": "yield",
                    "dex": "Autoscale",
                    "pair": f"{pool['firstTokenID']}/{pool['secondTokenID']}",
                    "pair_address": pool["address"],
                    "estimated_apy": pool.get("estimated_apy", 0),
                    "tvl_usd": float(pool.get("totalValueLockedUSD", 0)),
                    "volume_24h": float(pool.get("volumeUSD24h", 0)),
                    "confidence": 0.75,
                    "features": ["concentrated_liquidity", "dynamic_fees", "rewards"],
                    "rationale": f"Autoscale: {pool.get('estimated_apy', 0):.1f}% APY with optimization"
                })

            # Sort by APY and return top 5
            return sorted(opportunities, key=lambda x: x["estimated_apy"], reverse=True)[:5]

        except Exception as e:
            logger.error("Find yield opportunities failed", error=str(e))
            return []

    async def _find_grid_opportunities(
        self,
        state: AgentState,
        market_pulse: Dict
    ) -> List[Dict]:
        """Find grid trading opportunities."""
        try:
            # Grid trading works best in ranging markets
            volatility = market_pulse.get("volatility_index", 0)

            if volatility < 5 or volatility > 30:
                # Too stable or too volatile for grid trading
                return []

            params = state.get("strategy_params", {})
            token = params.get("token", "EGLD-000000")
            quote = params.get("quote_token", "USDC-c76f1f")

            pair_data = await xexchange_service.get_pair_data(token, quote)

            if not pair_data:
                return []

            current_price = Decimal(str(pair_data.get("firstTokenPriceUSD", 0)))

            return [{
                "type": "grid",
                "pair": f"{token}/{quote}",
                "current_price": float(current_price),
                "pair_address": pair_data["address"],
                "volatility": volatility,
                "confidence": 0.8,
                "rationale": f"Moderate volatility ({volatility:.1f}%) suitable for grid trading"
            }]

        except Exception as e:
            logger.error("Find grid opportunities failed", error=str(e))
            return []

    def _determine_market_state(self, market_pulse: Dict) -> str:
        """Determine overall market state."""
        sentiment = market_pulse.get("market_sentiment", "unknown")

        if sentiment == "stable":
            return "ranging"
        elif sentiment in ["moderate", "volatile"]:
            return "trending"
        elif sentiment == "highly_volatile":
            return "volatile"
        else:
            return "unknown"

    def _get_recommended_action(self, market_pulse: Dict) -> str:
        """Get recommended action based on market conditions."""
        sentiment = market_pulse.get("market_sentiment", "unknown")

        if sentiment in ["stable", "moderate"]:
            return "enter_position"
        elif sentiment == "volatile":
            return "reduce_exposure"
        elif sentiment == "highly_volatile":
            return "hold_cash"
        else:
            return "monitor"


# Agent instance
market_analysis_agent = MarketAnalysisAgent()
