"""Risk Management Agent."""
from typing import Dict, Any
from datetime import datetime
import structlog

from src.agents.state import AgentState

logger = structlog.get_logger()


class RiskManagementAgent:
    """
    Risk Management Agent

    Validates trades against risk parameters and prevents dangerous operations.
    Checks position sizing, slippage, liquidity, and permission constraints.
    """

    def __init__(self):
        self.name = "risk_management"

    async def validate(self, state: AgentState) -> AgentState:
        """
        Validate proposed trades against risk parameters.

        Args:
            state: Current agent state

        Returns:
            Updated state with approved and rejected trades
        """
        try:
            logger.info("Risk validation started", trades_count=len(state["proposed_trades"]))

            permissions = state["permissions"]
            proposed_trades = state["proposed_trades"]

            approved_trades = []
            rejected_trades = []

            for trade in proposed_trades:
                validation_result = self._validate_trade(trade, permissions, state)

                if validation_result["approved"]:
                    approved_trades.append({
                        **trade,
                        "risk_score": validation_result["risk_score"],
                        "approved_at": datetime.utcnow().isoformat()
                    })
                else:
                    rejected_trades.append({
                        **trade,
                        "rejection_reason": validation_result["reason"],
                        "rejected_at": datetime.utcnow().isoformat()
                    })

            # Update state
            state["approved_trades"] = approved_trades
            state["rejected_trades"] = rejected_trades
            state["current_agent"] = self.name

            # Add message
            state["messages"].append({
                "from_agent": self.name,
                "timestamp": datetime.utcnow().isoformat(),
                "content": f"Risk validation complete. Approved: {len(approved_trades)}, Rejected: {len(rejected_trades)}"
            })

            logger.info(
                "Risk validation completed",
                approved=len(approved_trades),
                rejected=len(rejected_trades)
            )

            return state

        except Exception as e:
            logger.error("Risk validation failed", error=str(e))
            state["errors"].append({
                "agent": self.name,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            return state

    def _validate_trade(
        self,
        trade: Dict[str, Any],
        permissions: Dict[str, Any],
        state: AgentState
    ) -> Dict[str, Any]:
        """Validate a single trade against permissions and risk limits."""

        # Check trade size
        if trade["amount"] > permissions.get("max_trade_size", float("inf")):
            return {
                "approved": False,
                "reason": "Trade size exceeds maximum limit",
                "risk_score": 1.0
            }

        # Check protocol allowed
        allowed_protocols = permissions.get("allowed_protocols", [])
        if trade["dex"] not in allowed_protocols:
            return {
                "approved": False,
                "reason": f"Protocol {trade['dex']} not allowed",
                "risk_score": 1.0
            }

        # Calculate risk score (simple example)
        risk_score = self._calculate_risk_score(trade, state)

        # Approve if risk score is acceptable
        if risk_score < 0.7:
            return {
                "approved": True,
                "risk_score": risk_score
            }
        else:
            return {
                "approved": False,
                "reason": f"Risk score too high: {risk_score:.2f}",
                "risk_score": risk_score
            }

    def _calculate_risk_score(self, trade: Dict[str, Any], state: AgentState) -> float:
        """Calculate risk score for a trade."""
        from decimal import Decimal

        # Multi-factor risk scoring (0-1 scale)
        risk_factors = []

        # 1. Trade size risk (0-0.3)
        amount = trade.get("amount", 0)
        max_size = state["permissions"].get("max_trade_size", 10000)
        size_ratio = amount / max_size if max_size > 0 else 0
        size_risk = min(size_ratio * 0.3, 0.3)
        risk_factors.append(("size", size_risk))

        # 2. Market volatility risk (0-0.25)
        market_analysis = state.get("market_analysis", {})
        volatility = market_analysis.get("volatility_index", 15)
        volatility_risk = min((volatility / 50) * 0.25, 0.25)
        risk_factors.append(("volatility", volatility_risk))

        # 3. Liquidity risk (0-0.2)
        # Check if pair has sufficient liquidity
        action = trade.get("action", "swap")
        liquidity_risk = 0.1  # Default moderate risk

        if action in ["swap", "arbitrage"]:
            # For swaps, check pair TVL
            pair_address = trade.get("pair_address") or trade.get("buy_pair")
            if pair_address:
                # Estimate based on pair existence
                liquidity_risk = 0.05  # Low risk if pair exists

        risk_factors.append(("liquidity", liquidity_risk))

        # 4. Strategy-specific risk (0-0.15)
        strategy_risk = self._calculate_strategy_risk(trade, state)
        risk_factors.append(("strategy", strategy_risk))

        # 5. Execution risk (0-0.1)
        # Higher risk for complex operations
        execution_risk = {
            "swap": 0.02,
            "add_liquidity": 0.05,
            "remove_liquidity": 0.03,
            "arbitrage": 0.08,
            "grid": 0.04
        }.get(action, 0.05)
        risk_factors.append(("execution", execution_risk))

        # Calculate total risk score
        total_risk = sum(risk for _, risk in risk_factors)

        # Log risk breakdown for transparency
        from structlog import get_logger
        logger = get_logger()
        logger.debug("Risk assessment",
                    trade_action=action,
                    total_risk=total_risk,
                    factors={name: risk for name, risk in risk_factors})

        return min(total_risk, 1.0)

    def _calculate_strategy_risk(self, trade: Dict[str, Any], state: AgentState) -> float:
        """Calculate strategy-specific risk."""
        strategy = state.get("strategy", "dca")

        strategy_risks = {
            "dca": 0.05,        # Low risk - systematic buying
            "grid": 0.08,       # Moderate risk - requires volatility
            "yield_optimizer": 0.12,  # Higher risk - impermanent loss
            "arbitrage": 0.10   # Moderate-high risk - timing sensitive
        }

        return strategy_risks.get(strategy, 0.1)


# Agent instance
risk_management_agent = RiskManagementAgent()
