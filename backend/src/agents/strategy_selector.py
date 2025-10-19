"""Intelligent Strategy Selector Agent.

Autonomously selects optimal trading strategy based on:
- Market conditions (volatility, trend, liquidity)
- User risk profile
- Historical performance
- Current portfolio state
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
from decimal import Decimal
import structlog

logger = structlog.get_logger()


class StrategySelector:
    """
    Intelligent strategy selection based on market analysis.

    Autonomy Levels:
    1. FULL_AUTO: AI selects and executes strategies without asking
    2. SEMI_AUTO: AI recommends, user approves major strategy changes
    3. MANUAL: User specifies strategy explicitly
    """

    # Strategy selection rules based on market conditions
    STRATEGY_RULES = {
        "arbitrage": {
            "conditions": {
                "volatility": {"min": 5, "max": 50},  # Moderate volatility
                "market_state": ["trending", "volatile"],
                "liquidity": "high",
                "time_sensitivity": "immediate"
            },
            "profitability": "high",
            "risk": "medium",
            "frequency": "high"
        },
        "dca": {
            "conditions": {
                "volatility": {"min": 0, "max": 100},  # Any volatility
                "market_state": ["ranging", "trending", "volatile"],
                "liquidity": "any",
                "time_sensitivity": "scheduled"
            },
            "profitability": "steady",
            "risk": "low",
            "frequency": "low"
        },
        "grid": {
            "conditions": {
                "volatility": {"min": 10, "max": 40},  # Moderate volatility
                "market_state": ["ranging"],  # Works best in sideways markets
                "liquidity": "medium",
                "time_sensitivity": "continuous"
            },
            "profitability": "medium",
            "risk": "medium",
            "frequency": "medium"
        },
        "yield_optimizer": {
            "conditions": {
                "volatility": {"min": 0, "max": 30},  # Low to moderate
                "market_state": ["stable", "ranging"],
                "liquidity": "high",
                "time_sensitivity": "periodic"
            },
            "profitability": "medium-high",
            "risk": "medium",
            "frequency": "low"
        }
    }

    def __init__(self):
        self.name = "strategy_selector"
        self.strategy_history: List[Dict[str, Any]] = []

    def select_optimal_strategy(
        self,
        market_analysis: Dict[str, Any],
        user_preferences: Dict[str, Any],
        current_portfolio: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Select optimal strategy based on current conditions.

        Args:
            market_analysis: Current market conditions from market analysis agent
            user_preferences: User risk profile and preferences
            current_portfolio: Current portfolio state (optional)

        Returns:
            Strategy selection with confidence score and reasoning
        """
        try:
            logger.info("Selecting optimal strategy")

            # Extract market conditions
            volatility = market_analysis.get("volatility_index", 15)
            market_state = market_analysis.get("market_state", "unknown")
            sentiment = market_analysis.get("market_sentiment", "unknown")
            tvl = market_analysis.get("total_tvl_usd", 0)

            # Score each strategy
            strategy_scores = {}

            for strategy_name, rules in self.STRATEGY_RULES.items():
                score = self._score_strategy(
                    strategy_name,
                    rules,
                    volatility,
                    market_state,
                    sentiment,
                    tvl,
                    user_preferences
                )
                strategy_scores[strategy_name] = score

            # Select best strategy
            best_strategy = max(strategy_scores, key=lambda k: strategy_scores[k]["total_score"])
            best_score = strategy_scores[best_strategy]

            # Build recommendation
            recommendation = {
                "selected_strategy": best_strategy,
                "confidence": best_score["total_score"],
                "reasoning": self._build_reasoning(
                    best_strategy,
                    best_score,
                    market_analysis
                ),
                "alternative_strategies": self._get_alternatives(strategy_scores, best_strategy),
                "market_conditions": {
                    "volatility": volatility,
                    "market_state": market_state,
                    "sentiment": sentiment
                },
                "selected_at": datetime.utcnow().isoformat()
            }

            # Log selection
            self.strategy_history.append(recommendation)

            logger.info(
                "Strategy selected",
                strategy=best_strategy,
                confidence=best_score["total_score"],
                reasoning=recommendation["reasoning"]
            )

            return recommendation

        except Exception as e:
            logger.error("Strategy selection failed", error=str(e))
            # Fallback to DCA (safest strategy)
            return {
                "selected_strategy": "dca",
                "confidence": 0.5,
                "reasoning": f"Fallback to DCA due to error: {str(e)}",
                "alternative_strategies": [],
                "selected_at": datetime.utcnow().isoformat(),
                "error": str(e)
            }

    def _score_strategy(
        self,
        strategy_name: str,
        rules: Dict[str, Any],
        volatility: float,
        market_state: str,
        sentiment: str,
        tvl: float,
        user_preferences: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Score a strategy based on current conditions."""
        conditions = rules["conditions"]
        score_details = {}

        # 1. Volatility match (0-30 points)
        vol_min = conditions["volatility"]["min"]
        vol_max = conditions["volatility"]["max"]

        if vol_min <= volatility <= vol_max:
            # Perfect match
            volatility_score = 30
        else:
            # Penalize based on distance from range
            if volatility < vol_min:
                distance = vol_min - volatility
            else:
                distance = volatility - vol_max
            volatility_score = max(0, 30 - (distance * 2))

        score_details["volatility_score"] = volatility_score

        # 2. Market state match (0-25 points)
        if market_state in conditions["market_state"]:
            market_state_score = 25
        elif conditions["market_state"] == ["any"]:
            market_state_score = 20
        else:
            market_state_score = 5

        score_details["market_state_score"] = market_state_score

        # 3. Risk tolerance match (0-20 points)
        user_risk_tolerance = user_preferences.get("risk_tolerance", "medium")
        strategy_risk = rules["risk"]

        risk_compatibility = {
            ("low", "low"): 20,
            ("low", "medium"): 10,
            ("low", "high"): 0,
            ("medium", "low"): 15,
            ("medium", "medium"): 20,
            ("medium", "high"): 10,
            ("high", "low"): 10,
            ("high", "medium"): 15,
            ("high", "high"): 20
        }

        risk_score = risk_compatibility.get((user_risk_tolerance, strategy_risk), 10)
        score_details["risk_score"] = risk_score

        # 4. Liquidity availability (0-15 points)
        required_liquidity = conditions["liquidity"]
        current_liquidity = "high" if tvl > 1_000_000 else "medium" if tvl > 100_000 else "low"

        liquidity_map = {
            ("high", "high"): 15,
            ("high", "medium"): 12,
            ("high", "low"): 10,
            ("medium", "high"): 10,
            ("medium", "medium"): 15,
            ("medium", "low"): 12,
            ("low", "high"): 5,
            ("low", "medium"): 8,
            ("low", "low"): 15,
            ("any", "high"): 15,
            ("any", "medium"): 15,
            ("any", "low"): 15
        }

        liquidity_score = liquidity_map.get((required_liquidity, current_liquidity), 10)
        score_details["liquidity_score"] = liquidity_score

        # 5. Historical performance (0-10 points)
        # TODO: Implement actual performance tracking
        performance_score = 8  # Placeholder
        score_details["performance_score"] = performance_score

        # Calculate total score (max 100)
        total_score = sum(score_details.values())
        score_details["total_score"] = total_score / 100  # Normalize to 0-1

        return score_details

    def _build_reasoning(
        self,
        strategy: str,
        score: Dict[str, Any],
        market_analysis: Dict[str, Any]
    ) -> str:
        """Build human-readable reasoning for strategy selection."""
        reasons = []

        # Market conditions
        volatility = market_analysis.get("volatility_index", 0)
        market_state = market_analysis.get("market_state", "unknown")
        sentiment = market_analysis.get("market_sentiment", "unknown")

        if strategy == "arbitrage":
            reasons.append(f"Market volatility ({volatility:.1f}%) creates arbitrage opportunities")
            reasons.append("High liquidity allows quick execution")

        elif strategy == "dca":
            reasons.append("Systematic buying reduces timing risk")
            if market_state == "volatile":
                reasons.append("Volatility makes DCA ideal for averaging entry price")

        elif strategy == "grid":
            if market_state == "ranging":
                reasons.append("Sideways market perfect for grid trading")
            reasons.append(f"Moderate volatility ({volatility:.1f}%) enables profit from oscillations")

        elif strategy == "yield_optimizer":
            reasons.append("Stable market conditions favor yield farming")
            reasons.append("High TVL indicates established liquidity pools")

        # Add confidence explanation
        confidence = score["total_score"]
        if confidence > 0.8:
            reasons.append("✅ Very high confidence in this strategy")
        elif confidence > 0.6:
            reasons.append("✅ Good confidence in this strategy")
        else:
            reasons.append("⚠️ Moderate confidence - monitor closely")

        return " | ".join(reasons)

    def _get_alternatives(
        self,
        strategy_scores: Dict[str, Dict[str, Any]],
        selected: str
    ) -> List[Dict[str, Any]]:
        """Get alternative strategies with scores."""
        alternatives = []

        for strategy, score in strategy_scores.items():
            if strategy != selected:
                alternatives.append({
                    "strategy": strategy,
                    "confidence": score["total_score"],
                    "score_breakdown": score
                })

        # Sort by confidence
        alternatives.sort(key=lambda x: x["confidence"], reverse=True)

        return alternatives[:2]  # Return top 2 alternatives

    def should_switch_strategy(
        self,
        current_strategy: str,
        current_performance: Dict[str, Any],
        market_analysis: Dict[str, Any],
        user_preferences: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Determine if strategy should be switched based on changing conditions.

        Args:
            current_strategy: Currently active strategy
            current_performance: Performance metrics of current strategy
            market_analysis: Latest market analysis
            user_preferences: User preferences

        Returns:
            Switch recommendation with reasoning
        """
        try:
            # Get optimal strategy for current conditions
            recommendation = self.select_optimal_strategy(
                market_analysis,
                user_preferences
            )

            optimal_strategy = recommendation["selected_strategy"]
            optimal_confidence = recommendation["confidence"]

            # Decision logic
            should_switch = False
            switch_reasoning = []

            # 1. If optimal strategy is different and has high confidence
            if optimal_strategy != current_strategy and optimal_confidence > 0.7:
                should_switch = True
                switch_reasoning.append(
                    f"{optimal_strategy} now has {optimal_confidence:.0%} confidence vs current {current_strategy}"
                )

            # 2. If current strategy is performing poorly
            win_rate = current_performance.get("win_rate", 0.5)
            if win_rate < 0.4:  # Less than 40% success rate
                should_switch = True
                switch_reasoning.append(
                    f"Current strategy win rate ({win_rate:.0%}) is below threshold"
                )

            # 3. If market conditions have significantly changed
            volatility_change = abs(
                market_analysis.get("volatility_index", 15) -
                self.strategy_history[-1]["market_conditions"]["volatility"] if self.strategy_history else 0
            )

            if volatility_change > 20:
                should_switch = True
                switch_reasoning.append(
                    f"Market volatility changed by {volatility_change:.1f}%"
                )

            return {
                "should_switch": should_switch,
                "current_strategy": current_strategy,
                "recommended_strategy": optimal_strategy,
                "confidence": optimal_confidence,
                "reasoning": " | ".join(switch_reasoning) if switch_reasoning else "Current strategy remains optimal",
                "recommendation": recommendation,
                "evaluated_at": datetime.utcnow().isoformat()
            }

        except Exception as e:
            logger.error("Strategy switch evaluation failed", error=str(e))
            return {
                "should_switch": False,
                "reasoning": f"Error evaluating switch: {str(e)}",
                "error": str(e)
            }


# Global instance
strategy_selector = StrategySelector()
