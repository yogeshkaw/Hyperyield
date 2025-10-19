"""Strategy Switcher Service.

Monitors market conditions, evaluates strategy performance, and automatically
switches strategies based on rules, volatility, and risk parameters.
"""
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum
import structlog

from src.services.market_monitor import market_monitor
from src.agents.risk_based_strategy_selector import risk_based_strategy_selector

logger = structlog.get_logger()


class SwitchTrigger(str, Enum):
    """Strategy switch trigger reasons."""
    VOLATILITY_THRESHOLD = "volatility_threshold"
    POOR_PERFORMANCE = "poor_performance"
    MARKET_REGIME_CHANGE = "market_regime_change"
    RISK_LIMIT_EXCEEDED = "risk_limit_exceeded"
    USER_PREFERENCE = "user_preference"
    AI_RECOMMENDATION = "ai_recommendation"


class MarketRegime(str, Enum):
    """Market regime classifications."""
    STABLE = "stable"
    TRENDING_UP = "trending_up"
    TRENDING_DOWN = "trending_down"
    VOLATILE = "volatile"
    CRISIS = "crisis"


class StrategySwitchDecision:
    """Strategy switch decision with reasoning."""

    def __init__(
        self,
        should_switch: bool,
        current_strategy: str,
        recommended_strategy: Optional[str] = None,
        trigger: Optional[SwitchTrigger] = None,
        confidence: float = 0.0,
        reasoning: List[str] = None,
        metrics: Dict[str, Any] = None
    ):
        self.should_switch = should_switch
        self.current_strategy = current_strategy
        self.recommended_strategy = recommended_strategy
        self.trigger = trigger
        self.confidence = confidence
        self.reasoning = reasoning or []
        self.metrics = metrics or {}
        self.timestamp = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "should_switch": self.should_switch,
            "current_strategy": self.current_strategy,
            "recommended_strategy": self.recommended_strategy,
            "trigger": self.trigger.value if self.trigger else None,
            "confidence": self.confidence,
            "reasoning": self.reasoning,
            "metrics": self.metrics,
            "timestamp": self.timestamp.isoformat()
        }


class StrategyPerformanceTracker:
    """Track strategy performance over time."""

    def __init__(self):
        # session_id -> strategy -> metrics
        self._performance: Dict[str, Dict[str, Dict[str, Any]]] = {}

    def record_trade(
        self,
        session_id: str,
        strategy: str,
        pnl: float,
        volume: float
    ) -> None:
        """Record a trade for performance tracking.

        Args:
            session_id: Session identifier
            strategy: Strategy name
            pnl: Trade PnL
            volume: Trade volume
        """
        if session_id not in self._performance:
            self._performance[session_id] = {}

        if strategy not in self._performance[session_id]:
            self._performance[session_id][strategy] = {
                "total_trades": 0,
                "winning_trades": 0,
                "losing_trades": 0,
                "total_pnl": 0.0,
                "total_volume": 0.0,
                "pnls": [],
                "started_at": datetime.utcnow(),
                "last_trade_at": None
            }

        perf = self._performance[session_id][strategy]
        perf["total_trades"] += 1
        perf["total_pnl"] += pnl
        perf["total_volume"] += volume
        perf["pnls"].append(pnl)
        perf["last_trade_at"] = datetime.utcnow()

        if pnl > 0:
            perf["winning_trades"] += 1
        elif pnl < 0:
            perf["losing_trades"] += 1

    def get_performance(
        self,
        session_id: str,
        strategy: str
    ) -> Optional[Dict[str, Any]]:
        """Get performance metrics for a strategy.

        Args:
            session_id: Session identifier
            strategy: Strategy name

        Returns:
            Performance metrics or None
        """
        if session_id not in self._performance:
            return None

        if strategy not in self._performance[session_id]:
            return None

        perf = self._performance[session_id][strategy].copy()

        # Calculate derived metrics
        if perf["total_trades"] > 0:
            perf["win_rate"] = perf["winning_trades"] / perf["total_trades"]
            perf["avg_pnl_per_trade"] = perf["total_pnl"] / perf["total_trades"]
        else:
            perf["win_rate"] = 0.0
            perf["avg_pnl_per_trade"] = 0.0

        # Calculate max drawdown
        if perf["pnls"]:
            cumulative = 0
            peak = 0
            max_dd = 0
            for pnl in perf["pnls"]:
                cumulative += pnl
                peak = max(peak, cumulative)
                drawdown = peak - cumulative
                max_dd = max(max_dd, drawdown)
            perf["max_drawdown"] = max_dd
        else:
            perf["max_drawdown"] = 0.0

        return perf


class StrategySwitcher:
    """
    Strategy Switcher Service.

    Monitors market conditions, evaluates strategy performance,
    and decides when to switch strategies based on:
    - Volatility thresholds
    - Performance metrics
    - Risk parameters
    - User constraints
    - Market regime changes
    """

    def __init__(self):
        """Initialize strategy switcher."""
        self._performance_tracker = StrategyPerformanceTracker()

        # Switch history: session_id -> list of switches
        self._switch_history: Dict[str, List[Dict[str, Any]]] = {}

        # Volatility thresholds for strategies
        self._volatility_thresholds = {
            "dca": {"min": 0, "max": 100, "optimal": (0, 30)},
            "grid": {"min": 0, "max": 100, "optimal": (10, 50)},
            "arbitrage": {"min": 10, "max": 100, "optimal": (15, 70)},
            "yield_optimizer": {"min": 0, "max": 60, "optimal": (0, 40)}
        }

        # Performance thresholds
        self._performance_thresholds = {
            "min_win_rate": 0.40,  # 40% minimum win rate
            "max_drawdown": 0.10,  # 10% max drawdown
            "min_trades_before_switch": 5  # Minimum trades before considering switch
        }

    async def evaluate_strategy_switch(
        self,
        session_id: str,
        current_strategy: str,
        risk_level: str,
        user_preferences: Optional[Dict[str, Any]] = None
    ) -> StrategySwitchDecision:
        """Evaluate if strategy should be switched.

        Args:
            session_id: Session identifier
            current_strategy: Current trading strategy
            risk_level: User's risk level (low, medium, high)
            user_preferences: Additional user preferences

        Returns:
            Strategy switch decision
        """
        try:
            logger.info(
                "evaluating_strategy_switch",
                session_id=session_id,
                current_strategy=current_strategy,
                risk_level=risk_level
            )

            reasoning = []
            metrics = {}

            # Get market conditions
            market_pulse = await market_monitor.get_market_pulse()
            volatility = market_pulse.get("volatility_index", 15)
            market_regime = self._determine_market_regime(market_pulse)

            metrics["volatility"] = volatility
            metrics["market_regime"] = market_regime.value

            reasoning.append(
                f"Current market: {market_regime.value}, volatility {volatility:.1f}%"
            )

            # Check 1: Volatility threshold
            volatility_check = self._check_volatility_threshold(
                current_strategy,
                volatility
            )

            if volatility_check["should_switch"]:
                # Use AI to select best strategy based on risk level
                market_analysis = {
                    "volatility_index": volatility,
                    "market_state": market_regime.value,
                    "market_sentiment": market_pulse.get("market_sentiment", "unknown"),
                    "total_tvl_usd": market_pulse.get("total_tvl_usd", 0),
                    "total_volume_24h": market_pulse.get("total_volume_24h_usd", 0)
                }

                ai_decision = risk_based_strategy_selector.select_strategy(
                    risk_level=risk_level,
                    market_analysis=market_analysis,
                    current_portfolio=None
                )

                recommended_strategy = ai_decision["selected_strategy"]

                reasoning.extend([
                    f"Volatility {volatility:.1f}% outside optimal range for {current_strategy}",
                    f"AI recommends: {recommended_strategy} (confidence: {ai_decision['confidence']:.0%})",
                    f"AI reasoning: {ai_decision['reasoning']}"
                ])

                return StrategySwitchDecision(
                    should_switch=True,
                    current_strategy=current_strategy,
                    recommended_strategy=recommended_strategy,
                    trigger=SwitchTrigger.VOLATILITY_THRESHOLD,
                    confidence=ai_decision["confidence"],
                    reasoning=reasoning,
                    metrics=metrics
                )

            # Check 2: Performance-based switching
            performance_check = await self._check_performance(
                session_id,
                current_strategy,
                risk_level
            )

            if performance_check["should_switch"]:
                reasoning.extend(performance_check["reasoning"])

                # Use AI to recommend new strategy
                market_analysis = {
                    "volatility_index": volatility,
                    "market_state": market_regime.value,
                    "market_sentiment": market_pulse.get("market_sentiment", "unknown"),
                    "total_tvl_usd": market_pulse.get("total_tvl_usd", 0),
                    "total_volume_24h": market_pulse.get("total_volume_24h_usd", 0)
                }

                ai_decision = risk_based_strategy_selector.select_strategy(
                    risk_level=risk_level,
                    market_analysis=market_analysis,
                    current_portfolio=None
                )

                return StrategySwitchDecision(
                    should_switch=True,
                    current_strategy=current_strategy,
                    recommended_strategy=ai_decision["selected_strategy"],
                    trigger=SwitchTrigger.POOR_PERFORMANCE,
                    confidence=0.75,
                    reasoning=reasoning,
                    metrics={**metrics, **performance_check["metrics"]}
                )

            # Check 3: Market regime change
            regime_check = self._check_market_regime_change(
                current_strategy,
                market_regime,
                risk_level
            )

            if regime_check["should_switch"]:
                reasoning.extend(regime_check["reasoning"])

                return StrategySwitchDecision(
                    should_switch=True,
                    current_strategy=current_strategy,
                    recommended_strategy=regime_check["recommended_strategy"],
                    trigger=SwitchTrigger.MARKET_REGIME_CHANGE,
                    confidence=regime_check["confidence"],
                    reasoning=reasoning,
                    metrics=metrics
                )

            # No switch needed
            reasoning.append(f"Strategy {current_strategy} performing well for current conditions")

            return StrategySwitchDecision(
                should_switch=False,
                current_strategy=current_strategy,
                confidence=0.8,
                reasoning=reasoning,
                metrics=metrics
            )

        except Exception as e:
            logger.error(
                "strategy_evaluation_error",
                session_id=session_id,
                error=str(e)
            )

            # Safe fallback: no switch
            return StrategySwitchDecision(
                should_switch=False,
                current_strategy=current_strategy,
                confidence=0.0,
                reasoning=[f"Error evaluating switch: {str(e)}"],
                metrics={}
            )

    def _check_volatility_threshold(
        self,
        strategy: str,
        volatility: float
    ) -> Dict[str, Any]:
        """Check if volatility is outside strategy's optimal range.

        Args:
            strategy: Current strategy
            volatility: Current volatility

        Returns:
            Check result
        """
        if strategy not in self._volatility_thresholds:
            return {"should_switch": False}

        thresholds = self._volatility_thresholds[strategy]
        optimal_min, optimal_max = thresholds["optimal"]

        if optimal_min <= volatility <= optimal_max:
            return {
                "should_switch": False,
                "reason": f"Volatility {volatility:.1f}% within optimal range"
            }

        return {
            "should_switch": True,
            "reason": f"Volatility {volatility:.1f}% outside optimal range [{optimal_min}-{optimal_max}]"
        }

    async def _check_performance(
        self,
        session_id: str,
        strategy: str,
        risk_level: str
    ) -> Dict[str, Any]:
        """Check strategy performance.

        Args:
            session_id: Session identifier
            strategy: Current strategy
            risk_level: User's risk level

        Returns:
            Performance check result
        """
        performance = self._performance_tracker.get_performance(session_id, strategy)

        if not performance:
            return {
                "should_switch": False,
                "reasoning": ["Insufficient performance data"],
                "metrics": {}
            }

        # Need minimum trades before evaluating
        if performance["total_trades"] < self._performance_thresholds["min_trades_before_switch"]:
            return {
                "should_switch": False,
                "reasoning": [
                    f"Only {performance['total_trades']} trades, "
                    f"need {self._performance_thresholds['min_trades_before_switch']} minimum"
                ],
                "metrics": performance
            }

        reasoning = []
        should_switch = False

        # Check win rate
        if performance["win_rate"] < self._performance_thresholds["min_win_rate"]:
            should_switch = True
            reasoning.append(
                f"Low win rate: {performance['win_rate']:.1%} "
                f"(minimum: {self._performance_thresholds['min_win_rate']:.1%})"
            )

        # Check drawdown
        if performance["max_drawdown"] > self._performance_thresholds["max_drawdown"]:
            should_switch = True
            reasoning.append(
                f"High drawdown: {performance['max_drawdown']:.1%} "
                f"(maximum: {self._performance_thresholds['max_drawdown']:.1%})"
            )

        # Check negative PnL
        if performance["total_pnl"] < 0:
            should_switch = True
            reasoning.append(
                f"Negative total PnL: ${performance['total_pnl']:.2f}"
            )

        return {
            "should_switch": should_switch,
            "reasoning": reasoning,
            "metrics": performance
        }

    def _check_market_regime_change(
        self,
        current_strategy: str,
        market_regime: MarketRegime,
        risk_level: str
    ) -> Dict[str, Any]:
        """Check if market regime requires strategy change.

        Args:
            current_strategy: Current strategy
            market_regime: Current market regime
            risk_level: User's risk level

        Returns:
            Regime check result
        """
        # Strategy recommendations by market regime and risk level
        regime_strategies = {
            MarketRegime.STABLE: {
                "low": "dca",
                "medium": "yield_optimizer",
                "high": "yield_optimizer"
            },
            MarketRegime.TRENDING_UP: {
                "low": "dca",
                "medium": "grid",
                "high": "arbitrage"
            },
            MarketRegime.TRENDING_DOWN: {
                "low": "dca",
                "medium": "dca",
                "high": "grid"
            },
            MarketRegime.VOLATILE: {
                "low": "yield_optimizer",
                "medium": "grid",
                "high": "arbitrage"
            },
            MarketRegime.CRISIS: {
                "low": "yield_optimizer",
                "medium": "yield_optimizer",
                "high": "yield_optimizer"
            }
        }

        recommended = regime_strategies.get(market_regime, {}).get(risk_level, current_strategy)

        if recommended != current_strategy:
            return {
                "should_switch": True,
                "recommended_strategy": recommended,
                "confidence": 0.70,
                "reasoning": [
                    f"Market regime {market_regime.value} better suited for {recommended}",
                    f"Risk level: {risk_level}"
                ]
            }

        return {
            "should_switch": False,
            "reasoning": [f"Strategy {current_strategy} suitable for {market_regime.value} regime"]
        }

    def _determine_market_regime(self, market_pulse: Dict[str, Any]) -> MarketRegime:
        """Determine current market regime from market pulse.

        Args:
            market_pulse: Market pulse data

        Returns:
            Market regime
        """
        volatility = market_pulse.get("volatility_index", 15)
        sentiment = market_pulse.get("market_sentiment", "unknown")

        if volatility > 60:
            return MarketRegime.CRISIS
        elif volatility > 40:
            return MarketRegime.VOLATILE
        elif sentiment == "stable":
            return MarketRegime.STABLE
        elif volatility < 15:
            return MarketRegime.STABLE
        else:
            # Could be trending up or down - would need price direction
            # For now, default to volatile
            return MarketRegime.VOLATILE

    def record_trade(
        self,
        session_id: str,
        strategy: str,
        pnl: float,
        volume: float
    ) -> None:
        """Record a trade for performance tracking.

        Args:
            session_id: Session identifier
            strategy: Strategy name
            pnl: Trade PnL
            volume: Trade volume
        """
        self._performance_tracker.record_trade(session_id, strategy, pnl, volume)

    def record_switch(
        self,
        session_id: str,
        old_strategy: str,
        new_strategy: str,
        trigger: SwitchTrigger,
        reasoning: List[str]
    ) -> None:
        """Record a strategy switch.

        Args:
            session_id: Session identifier
            old_strategy: Previous strategy
            new_strategy: New strategy
            trigger: Switch trigger
            reasoning: Reasoning for switch
        """
        if session_id not in self._switch_history:
            self._switch_history[session_id] = []

        switch_record = {
            "timestamp": datetime.utcnow().isoformat(),
            "old_strategy": old_strategy,
            "new_strategy": new_strategy,
            "trigger": trigger.value,
            "reasoning": reasoning
        }

        self._switch_history[session_id].append(switch_record)

        logger.info(
            "strategy_switch_recorded",
            session_id=session_id,
            old_strategy=old_strategy,
            new_strategy=new_strategy,
            trigger=trigger.value
        )

    def get_switch_history(self, session_id: str) -> List[Dict[str, Any]]:
        """Get strategy switch history for a session.

        Args:
            session_id: Session identifier

        Returns:
            List of switch records
        """
        return self._switch_history.get(session_id, [])


# Global instance
strategy_switcher = StrategySwitcher()
