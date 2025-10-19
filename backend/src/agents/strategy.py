"""Strategy Agent."""
from typing import Dict, Any
from datetime import datetime
import structlog

from src.agents.state import AgentState

logger = structlog.get_logger()


class StrategyAgent:
    """
    Strategy Agent

    Executes trading strategies based on market analysis.
    Supports DCA, grid trading, yield optimization, and arbitrage.
    """

    def __init__(self):
        self.name = "strategy"

    async def execute(self, state: AgentState) -> AgentState:
        """
        Execute trading strategy based on market conditions.

        Args:
            state: Current agent state

        Returns:
            Updated state with proposed trades
        """
        try:
            logger.info("Strategy execution started", strategy=state["strategy"])

            strategy = state["strategy"]
            opportunities = state.get("opportunities", [])

            proposed_trades = []

            if strategy == "dca":
                # Dollar Cost Averaging strategy
                proposed_trades = self._execute_dca_strategy(state, opportunities)
            elif strategy == "grid":
                proposed_trades = self._execute_grid_strategy(state, opportunities)
            elif strategy == "yield_optimizer":
                proposed_trades = self._execute_yield_optimizer(state, opportunities)
            elif strategy == "arbitrage":
                proposed_trades = self._execute_arbitrage_strategy(state, opportunities)

            # Update state
            state["proposed_trades"] = proposed_trades
            state["current_agent"] = self.name

            # Add message
            state["messages"].append({
                "from_agent": self.name,
                "timestamp": datetime.utcnow().isoformat(),
                "content": f"Strategy execution complete. Proposed {len(proposed_trades)} trades."
            })

            logger.info("Strategy execution completed", trades_count=len(proposed_trades))

            return state

        except Exception as e:
            logger.error("Strategy execution failed", error=str(e))
            state["errors"].append({
                "agent": self.name,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            return state

    def _execute_dca_strategy(self, state: AgentState, opportunities: list) -> list:
        """Execute DCA strategy."""
        trades = []

        # Check if there's a DCA opportunity
        dca_opportunity = next((o for o in opportunities if o["type"] == "dca"), None)

        if dca_opportunity:
            params = state["strategy_params"]
            amount = params.get("amount_per_interval", 100)

            trades.append({
                "action": "swap",
                "from_token": "USDC",
                "to_token": "EGLD",
                "amount": amount,
                "expected_output": amount / dca_opportunity["current_price"],
                "dex": "xExchange",
                "shard": 0,
                "rationale": dca_opportunity["rationale"]
            })

        return trades

    def _execute_grid_strategy(self, state: AgentState, opportunities: list) -> list:
        """Execute grid trading strategy."""
        trades = []

        grid_opportunity = next((o for o in opportunities if o["type"] == "grid"), None)

        if grid_opportunity:
            params = state["strategy_params"]
            grid_levels = params.get("grid_levels", 5)
            total_investment = params.get("total_investment", 1000)
            price_range_percent = params.get("price_range_percent", 10)  # +/- 10%

            current_price = grid_opportunity["current_price"]
            amount_per_level = total_investment / grid_levels

            # Calculate grid levels
            lower_bound = current_price * (1 - price_range_percent / 100)
            upper_bound = current_price * (1 + price_range_percent / 100)
            price_step = (upper_bound - lower_bound) / (grid_levels - 1)

            # Create buy orders below current price, sell orders above
            for i in range(grid_levels):
                level_price = lower_bound + (price_step * i)

                if level_price < current_price:
                    # Buy order
                    trades.append({
                        "action": "swap",
                        "from_token": "USDC",
                        "to_token": params.get("token", "EGLD"),
                        "amount": amount_per_level,
                        "target_price": level_price,
                        "expected_output": amount_per_level / level_price,
                        "dex": "xExchange",
                        "shard": 0,
                        "grid_level": i,
                        "order_type": "buy",
                        "rationale": f"Grid buy order at {level_price:.4f}"
                    })
                elif level_price > current_price:
                    # Sell order
                    trades.append({
                        "action": "swap",
                        "from_token": params.get("token", "EGLD"),
                        "to_token": "USDC",
                        "amount": amount_per_level / current_price,  # Amount in tokens
                        "target_price": level_price,
                        "expected_output": amount_per_level,
                        "dex": "xExchange",
                        "shard": 0,
                        "grid_level": i,
                        "order_type": "sell",
                        "rationale": f"Grid sell order at {level_price:.4f}"
                    })

        return trades

    def _execute_yield_optimizer(self, state: AgentState, opportunities: list) -> list:
        """Execute yield optimization strategy."""
        trades = []

        # Filter yield opportunities
        yield_opportunities = [o for o in opportunities if o["type"] == "yield"]

        if yield_opportunities:
            params = state["strategy_params"]
            max_allocation = params.get("max_allocation_per_pool", 5000)
            min_apy = params.get("min_apy", 10)

            # Sort by APY and select best opportunities
            best_opportunities = sorted(
                yield_opportunities,
                key=lambda x: x["estimated_apy"],
                reverse=True
            )[:3]  # Top 3 pools

            for opp in best_opportunities:
                if opp["estimated_apy"] >= min_apy:
                    pair_tokens = opp["pair"].split("/")
                    token_a, token_b = pair_tokens[0], pair_tokens[1]

                    # Calculate balanced allocation (50/50)
                    amount_per_token = max_allocation / 2

                    trades.append({
                        "action": "add_liquidity",
                        "token_a": token_a,
                        "token_b": token_b,
                        "amount_a": amount_per_token,
                        "amount_b": amount_per_token,
                        "pair_address": opp["pair_address"],
                        "estimated_apy": opp["estimated_apy"],
                        "tvl_usd": opp["tvl_usd"],
                        "dex": "xExchange",
                        "shard": 0,
                        "rationale": f"High yield pool with {opp['estimated_apy']:.1f}% APY"
                    })

        return trades

    def _execute_arbitrage_strategy(self, state: AgentState, opportunities: list) -> list:
        """Execute arbitrage strategy."""
        trades = []

        # Filter arbitrage opportunities
        arb_opportunities = [o for o in opportunities if o["type"] == "arbitrage"]

        if arb_opportunities:
            params = state["strategy_params"]
            max_trade_size = params.get("max_trade_size", 1000)
            min_profit = params.get("min_profit_percent", 1.0)

            # Execute top opportunities
            for opp in arb_opportunities[:5]:  # Top 5 arbitrage opportunities
                if opp["profit_percent"] >= min_profit:
                    # Calculate trade size (use smaller amount for safety)
                    trade_amount = min(max_trade_size, opp.get("optimal_amount", max_trade_size))

                    # Create two-step arbitrage trade
                    trades.append({
                        "action": "arbitrage",
                        "token": opp["token"],
                        "buy_pair": opp["buy_pair"],
                        "sell_pair": opp["sell_pair"],
                        "buy_price": opp["buy_price"],
                        "sell_price": opp["sell_price"],
                        "amount": trade_amount,
                        "expected_profit": trade_amount * (opp["profit_percent"] / 100),
                        "profit_percent": opp["profit_percent"],
                        "estimated_gas_cost": opp.get("estimated_gas_cost", 0.01),
                        "dex": "xExchange",
                        "shard": 0,
                        "rationale": f"Arbitrage opportunity with {opp['profit_percent']:.2f}% profit"
                    })

        return trades


# Agent instance
strategy_agent = StrategyAgent()
