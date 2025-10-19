"""Risk-Driven AI Strategy Selector.

User sets ONLY risk level (low, medium, high).
AI autonomously selects best strategy based on:
1. User's risk tolerance
2. Market patterns and conditions
3. Real-time opportunities

The AI thinks through the decision and explains its reasoning.
"""
from typing import Dict, Any, List
from datetime import datetime
from decimal import Decimal
import structlog

logger = structlog.get_logger()


class RiskBasedStrategySelector:
    """
    AI that selects strategy based purely on risk level + market analysis.

    Risk Levels:
    - LOW: Conservative, capital preservation focus
    - MEDIUM: Balanced risk/reward
    - HIGH: Aggressive, maximum returns
    """

    # Risk-constrained strategy mapping
    RISK_STRATEGIES = {
        "low": {
            "allowed": ["dca", "yield_optimizer"],
            "forbidden": ["arbitrage"],  # Too time-sensitive
            "preferences": {
                "dca": {
                    "weight": 1.2,  # Prefer DCA for low risk
                    "max_trade_size_multiplier": 0.5,  # Smaller trades
                    "conditions": "Systematic buying, no timing risk"
                },
                "yield_optimizer": {
                    "weight": 1.0,
                    "min_tvl": 1_000_000,  # Only established pools
                    "min_apy": 10,
                    "max_apy": 30,  # Avoid suspicious high APY
                    "conditions": "Established pools only, moderate APY"
                }
            }
        },
        "medium": {
            "allowed": ["dca", "grid", "yield_optimizer", "arbitrage"],
            "forbidden": [],
            "preferences": {
                "grid": {
                    "weight": 1.3,  # Prefer grid for medium risk
                    "optimal_volatility": (10, 40),
                    "conditions": "Ranging markets, moderate volatility"
                },
                "yield_optimizer": {
                    "weight": 1.1,
                    "min_tvl": 500_000,
                    "min_apy": 15,
                    "max_apy": 50,
                    "conditions": "Good pools, competitive APY"
                },
                "arbitrage": {
                    "weight": 1.0,
                    "min_profit": 0.8,  # Higher threshold
                    "conditions": "Only clear opportunities"
                },
                "dca": {
                    "weight": 0.8,  # Lower preference
                    "conditions": "Fallback for volatile markets"
                }
            }
        },
        "high": {
            "allowed": ["arbitrage", "grid", "yield_optimizer"],
            "forbidden": ["dca"],  # Too slow for high risk
            "preferences": {
                "arbitrage": {
                    "weight": 1.5,  # Strongly prefer arbitrage
                    "min_profit": 0.3,  # Lower threshold, more opportunities
                    "max_gas_ratio": 0.3,  # Accept higher gas costs
                    "conditions": "All profitable opportunities"
                },
                "yield_optimizer": {
                    "weight": 1.2,
                    "min_tvl": 100_000,  # Accept smaller pools
                    "min_apy": 30,  # High APY only
                    "conditions": "High-yield pools, accept more risk"
                },
                "grid": {
                    "weight": 1.0,
                    "optimal_volatility": (20, 60),  # Higher volatility range
                    "conditions": "Volatile markets for more trades"
                }
            }
        }
    }

    def __init__(self):
        self.name = "risk_based_strategy_selector"
        self.decision_history: List[Dict[str, Any]] = []

    def select_strategy(
        self,
        risk_level: str,
        market_analysis: Dict[str, Any],
        current_portfolio: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        AI selects optimal strategy based on risk level + market analysis.

        Args:
            risk_level: User's risk tolerance (low, medium, high)
            market_analysis: Current market conditions
            current_portfolio: Current portfolio state (optional)

        Returns:
            AI decision with full thought process
        """
        try:
            risk_level = risk_level.lower()
            if risk_level not in ["low", "medium", "high"]:
                risk_level = "medium"  # Default fallback

            logger.info("AI analyzing market for strategy selection", risk_level=risk_level)

            # Extract market conditions
            volatility = market_analysis.get("volatility_index", 15)
            market_state = market_analysis.get("market_state", "unknown")
            sentiment = market_analysis.get("market_sentiment", "unknown")
            tvl = market_analysis.get("total_tvl_usd", 0)
            volume_24h = market_analysis.get("total_volume_24h", 0)

            # AI Thinking Process
            thought_process = []
            thought_process.append(f"🧠 Analyzing with risk level: {risk_level.upper()}")
            thought_process.append(f"📊 Market: {market_state}, volatility {volatility:.1f}%, sentiment {sentiment}")

            # Get allowed strategies for this risk level
            risk_config = self.RISK_STRATEGIES[risk_level]
            allowed_strategies = risk_config["allowed"]
            thought_process.append(f"🎯 Allowed strategies for {risk_level} risk: {', '.join(allowed_strategies)}")

            # Score each allowed strategy
            strategy_scores = {}
            for strategy in allowed_strategies:
                score = self._score_strategy_for_risk(
                    strategy=strategy,
                    risk_level=risk_level,
                    risk_config=risk_config,
                    volatility=volatility,
                    market_state=market_state,
                    tvl=tvl,
                    volume_24h=volume_24h,
                    thought_process=thought_process
                )
                strategy_scores[strategy] = score

            # Select best strategy
            best_strategy = max(strategy_scores, key=lambda k: strategy_scores[k]["final_score"])
            best_score = strategy_scores[best_strategy]

            thought_process.append(f"")
            thought_process.append(f"✅ DECISION: {best_strategy.upper()}")
            thought_process.append(f"📈 Confidence: {best_score['final_score']:.0%}")
            thought_process.append(f"💡 Reasoning: {best_score['reasoning']}")

            # Build decision
            decision = {
                "selected_strategy": best_strategy,
                "confidence": best_score["final_score"],
                "risk_level": risk_level,
                "reasoning": best_score["reasoning"],
                "thought_process": thought_process,
                "market_snapshot": {
                    "volatility": volatility,
                    "state": market_state,
                    "sentiment": sentiment,
                    "tvl_usd": tvl
                },
                "risk_constraints": {
                    "allowed_strategies": allowed_strategies,
                    "forbidden_strategies": risk_config["forbidden"],
                    "max_trade_size_multiplier": self._get_risk_multiplier(risk_level)
                },
                "alternative_strategies": [
                    {
                        "strategy": s,
                        "score": strategy_scores[s]["final_score"],
                        "reasoning": strategy_scores[s]["reasoning"]
                    }
                    for s in allowed_strategies if s != best_strategy
                ],
                "selected_at": datetime.utcnow().isoformat()
            }

            # Log decision
            self.decision_history.append(decision)

            logger.info(
                "AI strategy selected",
                strategy=best_strategy,
                confidence=best_score["final_score"],
                risk_level=risk_level
            )

            return decision

        except Exception as e:
            logger.error("AI strategy selection failed", error=str(e))
            # Safe fallback based on risk level
            fallback_strategy = {
                "low": "dca",
                "medium": "grid",
                "high": "arbitrage"
            }.get(risk_level, "dca")

            return {
                "selected_strategy": fallback_strategy,
                "confidence": 0.5,
                "risk_level": risk_level,
                "reasoning": f"Fallback to {fallback_strategy} due to error: {str(e)}",
                "thought_process": [f"❌ Error occurred, using safe fallback: {fallback_strategy}"],
                "error": str(e),
                "selected_at": datetime.utcnow().isoformat()
            }

    def _score_strategy_for_risk(
        self,
        strategy: str,
        risk_level: str,
        risk_config: Dict[str, Any],
        volatility: float,
        market_state: str,
        tvl: float,
        volume_24h: float,
        thought_process: List[str]
    ) -> Dict[str, Any]:
        """Score a strategy based on risk constraints and market conditions."""

        strategy_prefs = risk_config["preferences"].get(strategy, {})
        base_weight = strategy_prefs.get("weight", 1.0)

        thought_process.append(f"")
        thought_process.append(f"🔍 Evaluating {strategy.upper()}:")

        # Start with base weight
        score = base_weight * 50  # Max 50 points from weight
        thought_process.append(f"   Base weight: {base_weight}x → {score:.0f} points")

        reasons = []

        # 1. Market condition match (0-30 points)
        if strategy == "arbitrage":
            if volatility > 10:
                market_score = min(30, volatility * 1.5)
                reasons.append(f"High volatility ({volatility:.1f}%) creates arbitrage opportunities")
            else:
                market_score = 10
                reasons.append(f"Low volatility ({volatility:.1f}%) limits arbitrage")
            score += market_score
            thought_process.append(f"   Market fit: +{market_score:.0f} points")

        elif strategy == "dca":
            # DCA works in any market
            market_score = 25
            reasons.append("DCA works in any market condition")
            score += market_score
            thought_process.append(f"   Market fit: +{market_score:.0f} points")

        elif strategy == "grid":
            optimal_range = strategy_prefs.get("optimal_volatility", (10, 40))
            if optimal_range[0] <= volatility <= optimal_range[1]:
                market_score = 30
                reasons.append(f"Volatility ({volatility:.1f}%) perfect for grid trading")
            else:
                market_score = max(0, 30 - abs(volatility - sum(optimal_range)/2))
                reasons.append(f"Volatility ({volatility:.1f}%) suboptimal for grid")
            score += market_score
            thought_process.append(f"   Market fit: +{market_score:.0f} points")

        elif strategy == "yield_optimizer":
            # Check TVL and APY requirements
            min_tvl = strategy_prefs.get("min_tvl", 0)
            if tvl >= min_tvl:
                market_score = 25
                reasons.append(f"Sufficient liquidity (${tvl:,.0f})")
            else:
                market_score = 10
                reasons.append(f"Low liquidity (${tvl:,.0f})")
            score += market_score
            thought_process.append(f"   Market fit: +{market_score:.0f} points")

        # 2. Risk alignment (0-20 points)
        risk_alignment = 20  # Full points if allowed for this risk level
        score += risk_alignment
        thought_process.append(f"   Risk alignment: +{risk_alignment:.0f} points")

        # Normalize to 0-1 scale
        final_score = min(1.0, score / 100)

        # Build reasoning
        reasoning = " | ".join(reasons)
        thought_process.append(f"   Final score: {final_score:.0%}")

        return {
            "final_score": final_score,
            "reasoning": reasoning,
            "base_weight": base_weight,
            "market_conditions": strategy_prefs.get("conditions", "")
        }

    def _get_risk_multiplier(self, risk_level: str) -> float:
        """Get trade size multiplier based on risk level."""
        multipliers = {
            "low": 0.5,      # 50% of max allowed
            "medium": 1.0,   # 100% of max allowed
            "high": 1.5      # 150% of max allowed (if VC permits)
        }
        return multipliers.get(risk_level, 1.0)

    def get_risk_adjusted_params(
        self,
        strategy: str,
        risk_level: str,
        base_params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Adjust strategy parameters based on risk level.

        Args:
            strategy: Selected strategy
            risk_level: User's risk level
            base_params: Base strategy parameters

        Returns:
            Risk-adjusted parameters
        """
        risk_config = self.RISK_STRATEGIES.get(risk_level, {})
        strategy_prefs = risk_config.get("preferences", {}).get(strategy, {})

        adjusted = base_params.copy()

        # Apply risk-specific adjustments
        if strategy == "arbitrage":
            adjusted["min_profit_percent"] = strategy_prefs.get("min_profit", 0.5)
            adjusted["max_gas_ratio"] = strategy_prefs.get("max_gas_ratio", 0.2)

        elif strategy == "yield_optimizer":
            adjusted["min_apy"] = strategy_prefs.get("min_apy", 10)
            adjusted["max_apy"] = strategy_prefs.get("max_apy", 100)
            adjusted["min_tvl"] = strategy_prefs.get("min_tvl", 500_000)

        elif strategy == "grid":
            optimal_vol = strategy_prefs.get("optimal_volatility", (10, 40))
            adjusted["optimal_volatility_range"] = optimal_vol

        elif strategy == "dca":
            # DCA adjustments based on risk
            if risk_level == "low":
                adjusted["amount_per_interval"] = adjusted.get("amount_per_interval", 100) * 0.5
                adjusted["interval_hours"] = 24  # More frequent for low risk

        return adjusted


# Global instance
risk_based_strategy_selector = RiskBasedStrategySelector()
