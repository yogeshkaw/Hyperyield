# Strategy Switching System Design

## Overview

The Strategy Switching System enables automatic and intelligent switching between trading strategies based on market conditions, performance metrics, and risk parameters. This document details the decision-making process, switching logic, and implementation architecture.

## Strategy Switching Decision Tree

### High-Level Decision Flow

```
Market Data Input
       │
       ▼
┌────────────────────┐
│ Data Collection    │
│ - Volatility       │
│ - Liquidity        │
│ - Trend            │
│ - Sentiment        │
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│ Condition          │
│ Evaluation         │
│ (Decision Tree)    │
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│ Strategy Scoring   │
│ (All Strategies)   │
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│ Compare with       │
│ Current Strategy   │
└─────────┬──────────┘
          │
          ▼
    Switch Needed?
       /     \
     No      Yes
     │        │
     ▼        ▼
  Continue  Execute Switch
```

## Decision Tree Logic

### Level 1: Market Condition Classification

```
IF volatility_index < 10:
    market_state = "LOW_VOLATILITY"
ELIF volatility_index >= 10 AND volatility_index < 25:
    market_state = "MODERATE_VOLATILITY"
ELIF volatility_index >= 25 AND volatility_index < 40:
    market_state = "HIGH_VOLATILITY"
ELSE:
    market_state = "EXTREME_VOLATILITY"

IF liquidity_usd < 500000:
    liquidity_state = "LOW_LIQUIDITY"
ELIF liquidity_usd >= 500000 AND liquidity_usd < 2000000:
    liquidity_state = "MODERATE_LIQUIDITY"
ELSE:
    liquidity_state = "HIGH_LIQUIDITY"

IF trend_strength < 0.3:
    trend_state = "SIDEWAYS"
ELIF trend_strength >= 0.3 AND trend_strength < 0.6:
    trend_state = "WEAK_TREND"
ELSE:
    trend_state = "STRONG_TREND"
```

### Level 2: Strategy Suitability Scoring

```python
Strategy Suitability Matrix:

┌─────────────────┬────────┬────────┬────────┬────────┬───────────┐
│ Market State    │  DCA   │  Grid  │ Yield  │  Arb   │ Rebalance │
├─────────────────┼────────┼────────┼────────┼────────┼───────────┤
│ LOW_VOL +       │  0.9   │  0.4   │  0.8   │  0.3   │   0.7     │
│ HIGH_LIQ +      │        │        │        │        │           │
│ SIDEWAYS        │        │        │        │        │           │
├─────────────────┼────────┼────────┼────────┼────────┼───────────┤
│ MODERATE_VOL +  │  0.7   │  0.9   │  0.7   │  0.6   │   0.6     │
│ HIGH_LIQ +      │        │        │        │        │           │
│ SIDEWAYS        │        │        │        │        │           │
├─────────────────┼────────┼────────┼────────┼────────┼───────────┤
│ HIGH_VOL +      │  0.5   │  0.8   │  0.4   │  0.8   │   0.4     │
│ HIGH_LIQ +      │        │        │        │        │           │
│ ANY_TREND       │        │        │        │        │           │
├─────────────────┼────────┼────────┼────────┼────────┼───────────┤
│ ANY_VOL +       │  0.6   │  0.3   │  0.9   │  0.4   │   0.8     │
│ HIGH_LIQ +      │        │        │        │        │           │
│ STRONG_TREND    │        │        │        │        │           │
├─────────────────┼────────┼────────┼────────┼────────┼───────────┤
│ EXTREME_VOL +   │  0.3   │  0.2   │  0.2   │  0.6   │   0.2     │
│ ANY_LIQ +       │        │        │        │        │           │
│ ANY_TREND       │        │        │        │        │           │
└─────────────────┴────────┴────────┴────────┴────────┴───────────┘
```

### Level 3: User Constraints Filter

```
FOR each strategy:
    IF strategy not in user.allowed_strategies:
        score = 0

    IF strategy.required_capital > user.available_capital:
        score = score * 0.5

    IF strategy.risk_level > user.risk_tolerance:
        score = score * 0.3
```

### Level 4: Performance Adjustment

```
FOR each strategy:
    IF strategy == current_strategy:
        recent_performance = calculate_recent_performance()

        IF recent_performance.win_rate < 0.5:
            score = score * 0.8  # Penalize poor performance

        IF recent_performance.drawdown > max_acceptable_drawdown:
            score = score * 0.6  # Heavy penalty for drawdown
```

### Level 5: Switch Decision

```
best_strategy = strategy_with_highest_score()
current_strategy_score = scores[current_strategy]

# Require minimum improvement threshold to switch (prevent thrashing)
SWITCH_THRESHOLD = 0.15  # 15% improvement required

IF (best_strategy != current_strategy) AND
   (best_strategy.score > current_strategy_score + SWITCH_THRESHOLD):

    # Additional checks
    IF time_since_last_switch < MIN_STRATEGY_DURATION:
        REJECT_SWITCH  # Don't switch too frequently

    IF has_open_positions() AND not can_close_safely():
        DEFER_SWITCH  # Wait until positions can be closed

    # Execute switch
    APPROVE_SWITCH
ELSE:
    KEEP_CURRENT_STRATEGY
```

## Complete Decision Tree Pseudocode

```python
def evaluate_strategy_switch(
    market_data: MarketData,
    current_strategy: str,
    user_constraints: UserConstraints,
    performance_history: PerformanceHistory
) -> SwitchDecision:
    """
    Evaluate whether to switch trading strategies
    """

    # Step 1: Classify market conditions
    market_state = classify_market_conditions(market_data)

    # Step 2: Calculate base suitability scores for all strategies
    strategy_scores = {}
    for strategy in ALL_STRATEGIES:
        base_score = get_base_suitability_score(
            strategy,
            market_state
        )
        strategy_scores[strategy] = base_score

    # Step 3: Apply user constraint filters
    for strategy, score in strategy_scores.items():
        if not is_allowed_by_user(strategy, user_constraints):
            strategy_scores[strategy] = 0.0
            continue

        # Adjust for capital constraints
        if requires_more_capital(strategy, user_constraints):
            strategy_scores[strategy] *= 0.5

        # Adjust for risk tolerance
        if exceeds_risk_tolerance(strategy, user_constraints):
            strategy_scores[strategy] *= 0.3

    # Step 4: Adjust based on recent performance
    current_performance = performance_history.get_recent_performance(
        current_strategy,
        days=7
    )

    if current_performance.win_rate < 0.5:
        strategy_scores[current_strategy] *= 0.8

    if current_performance.drawdown > user_constraints.max_drawdown:
        strategy_scores[current_strategy] *= 0.6

    # Step 5: Select best strategy
    best_strategy = max(strategy_scores, key=strategy_scores.get)
    best_score = strategy_scores[best_strategy]
    current_score = strategy_scores[current_strategy]

    # Step 6: Determine if switch is warranted
    if best_strategy == current_strategy:
        return SwitchDecision(
            should_switch=False,
            recommended_strategy=current_strategy,
            confidence=current_score,
            reason="Current strategy is optimal"
        )

    # Require minimum improvement threshold
    improvement = best_score - current_score
    if improvement < SWITCH_THRESHOLD:
        return SwitchDecision(
            should_switch=False,
            recommended_strategy=current_strategy,
            confidence=current_score,
            reason=f"Insufficient improvement ({improvement:.2%} < {SWITCH_THRESHOLD:.2%})"
        )

    # Check minimum strategy duration
    if time_since_last_switch() < MIN_STRATEGY_DURATION:
        return SwitchDecision(
            should_switch=False,
            recommended_strategy=current_strategy,
            confidence=current_score,
            reason="Minimum strategy duration not met",
            deferred_strategy=best_strategy,
            deferred_until=last_switch_time + MIN_STRATEGY_DURATION
        )

    # Check if positions can be closed safely
    if has_open_positions() and not can_close_positions_safely():
        return SwitchDecision(
            should_switch=False,
            recommended_strategy=current_strategy,
            confidence=current_score,
            reason="Cannot safely close current positions",
            deferred_strategy=best_strategy
        )

    # Approve switch
    return SwitchDecision(
        should_switch=True,
        recommended_strategy=best_strategy,
        confidence=best_score,
        reason=f"Market conditions favor {best_strategy} (improvement: {improvement:.2%})",
        market_conditions=market_state,
        comparison={
            "current": {"strategy": current_strategy, "score": current_score},
            "recommended": {"strategy": best_strategy, "score": best_score}
        }
    )
```

## Strategy Profiles

### 1. Dollar Cost Averaging (DCA)

**Best Conditions**:
- Low to moderate volatility (< 25%)
- High liquidity (> $1M)
- Sideways or weak trend markets
- Stable market sentiment

**Scoring Formula**:
```python
dca_score = (
    (1 - volatility_normalized) * 0.3 +
    liquidity_normalized * 0.3 +
    (1 - trend_strength) * 0.2 +
    sentiment_stability * 0.2
)
```

**When to Switch TO DCA**:
- Volatility drops below 25%
- Market becomes range-bound
- User wants consistent accumulation

**When to Switch FROM DCA**:
- Volatility exceeds 30%
- Strong trending market emerges
- Better yield opportunities available

### 2. Grid Trading

**Best Conditions**:
- Moderate to high volatility (20-40%)
- High liquidity (> $2M)
- Sideways or ranging markets
- Predictable price oscillations

**Scoring Formula**:
```python
grid_score = (
    volatility_in_range(20, 40) * 0.4 +
    liquidity_normalized * 0.3 +
    (1 - trend_strength) * 0.2 +
    price_oscillation_score * 0.1
)
```

**When to Switch TO Grid**:
- Volatility enters 20-40% range
- Market shows ranging behavior
- Multiple support/resistance levels identified

**When to Switch FROM Grid**:
- Volatility too low (< 15%) or too high (> 45%)
- Strong breakout trend emerges
- Liquidity drops significantly

### 3. Yield Optimizer

**Best Conditions**:
- Any volatility (not critical)
- High liquidity (> $1M in pools)
- Strong trending markets (accumulation phase)
- High APY opportunities available

**Scoring Formula**:
```python
yield_score = (
    available_apy_normalized * 0.4 +
    liquidity_normalized * 0.3 +
    trend_strength * 0.2 +
    protocol_safety_score * 0.1
)
```

**When to Switch TO Yield**:
- High APY opportunities detected (> 15%)
- User wants passive income
- Market trending allows for accumulation

**When to Switch FROM Yield**:
- APY drops below minimum threshold
- Better active trading opportunities
- Liquidity concerns in pools

### 4. Arbitrage

**Best Conditions**:
- High volatility (> 25%)
- High liquidity across multiple DEXes
- Price discrepancies detected
- Fast execution possible

**Scoring Formula**:
```python
arb_score = (
    price_discrepancy_score * 0.4 +
    liquidity_normalized * 0.3 +
    volatility_normalized * 0.2 +
    execution_speed_score * 0.1
)
```

**When to Switch TO Arbitrage**:
- Price discrepancies > 1% detected
- High volatility creates opportunities
- Sufficient liquidity on both sides

**When to Switch FROM Arbitrage**:
- Price discrepancies disappear
- Liquidity insufficient
- Gas costs exceed profit potential

### 5. Rebalancing

**Best Conditions**:
- Any volatility (reactive to drift)
- High liquidity (> $1M)
- Strong trending markets
- Portfolio drift > threshold

**Scoring Formula**:
```python
rebalance_score = (
    portfolio_drift * 0.4 +
    trend_strength * 0.3 +
    liquidity_normalized * 0.2 +
    time_since_last_rebalance * 0.1
)
```

**When to Switch TO Rebalance**:
- Portfolio drift exceeds 5%
- Strong trend causes imbalance
- Scheduled rebalancing due

**When to Switch FROM Rebalance**:
- Portfolio balanced
- Better active strategy available
- Insufficient liquidity for rebalance

## Implementation Architecture

### Strategy Evaluator

```python
from typing import Dict, List
from dataclasses import dataclass
from enum import Enum

class StrategyType(Enum):
    DCA = "dca"
    GRID = "grid"
    YIELD_OPTIMIZER = "yield_optimizer"
    ARBITRAGE = "arbitrage"
    REBALANCING = "rebalancing"


@dataclass
class MarketConditions:
    volatility_index: float  # 0-100
    liquidity_usd: float
    trend_strength: float  # -1 to 1
    sentiment: str
    price_discrepancies: List[Dict]
    apy_opportunities: List[Dict]


@dataclass
class UserConstraints:
    allowed_strategies: List[StrategyType]
    max_trade_size: float
    risk_tolerance: str  # low, medium, high
    available_capital: float
    max_drawdown: float


@dataclass
class PerformanceMetrics:
    win_rate: float
    total_trades: int
    avg_profit: float
    sharpe_ratio: float
    max_drawdown: float
    profit_factor: float


@dataclass
class SwitchDecision:
    should_switch: bool
    recommended_strategy: StrategyType
    confidence: float
    reason: str
    market_conditions: MarketConditions = None
    comparison: Dict = None
    deferred_strategy: StrategyType = None
    deferred_until: str = None


class StrategyEvaluator:
    """Evaluate and recommend trading strategies"""

    SWITCH_THRESHOLD = 0.15  # 15% improvement required
    MIN_STRATEGY_DURATION = 3600  # 1 hour in seconds

    def __init__(self):
        self.last_switch_time = None
        self.current_strategy = None

    def evaluate(
        self,
        market_conditions: MarketConditions,
        current_strategy: StrategyType,
        user_constraints: UserConstraints,
        performance_history: Dict[StrategyType, PerformanceMetrics]
    ) -> SwitchDecision:
        """Main evaluation method"""

        # Step 1: Calculate strategy scores
        scores = self._calculate_strategy_scores(
            market_conditions,
            user_constraints,
            performance_history
        )

        # Step 2: Make switch decision
        return self._make_switch_decision(
            scores,
            current_strategy,
            market_conditions
        )

    def _calculate_strategy_scores(
        self,
        market: MarketConditions,
        constraints: UserConstraints,
        performance: Dict[StrategyType, PerformanceMetrics]
    ) -> Dict[StrategyType, float]:
        """Calculate suitability scores for all strategies"""

        scores = {}

        # DCA scoring
        scores[StrategyType.DCA] = self._score_dca(market, constraints)

        # Grid scoring
        scores[StrategyType.GRID] = self._score_grid(market, constraints)

        # Yield optimizer scoring
        scores[StrategyType.YIELD_OPTIMIZER] = self._score_yield(
            market, constraints
        )

        # Arbitrage scoring
        scores[StrategyType.ARBITRAGE] = self._score_arbitrage(
            market, constraints
        )

        # Rebalancing scoring
        scores[StrategyType.REBALANCING] = self._score_rebalancing(
            market, constraints
        )

        # Apply performance adjustments
        for strategy in scores:
            if strategy in performance:
                scores[strategy] = self._adjust_for_performance(
                    scores[strategy],
                    performance[strategy]
                )

        return scores

    def _score_dca(
        self,
        market: MarketConditions,
        constraints: UserConstraints
    ) -> float:
        """Score DCA strategy suitability"""

        if StrategyType.DCA not in constraints.allowed_strategies:
            return 0.0

        volatility_score = 1 - min(market.volatility_index / 100, 1.0)
        liquidity_score = min(market.liquidity_usd / 2000000, 1.0)
        trend_score = 1 - abs(market.trend_strength)

        score = (
            volatility_score * 0.4 +
            liquidity_score * 0.3 +
            trend_score * 0.3
        )

        return score

    def _score_grid(
        self,
        market: MarketConditions,
        constraints: UserConstraints
    ) -> float:
        """Score Grid trading strategy suitability"""

        if StrategyType.GRID not in constraints.allowed_strategies:
            return 0.0

        # Optimal volatility range: 20-40%
        if 20 <= market.volatility_index <= 40:
            volatility_score = 1.0
        elif market.volatility_index < 20:
            volatility_score = market.volatility_index / 20
        else:
            volatility_score = max(0, 1 - (market.volatility_index - 40) / 40)

        liquidity_score = min(market.liquidity_usd / 2000000, 1.0)
        trend_score = 1 - abs(market.trend_strength)

        score = (
            volatility_score * 0.5 +
            liquidity_score * 0.3 +
            trend_score * 0.2
        )

        return score

    def _score_yield(
        self,
        market: MarketConditions,
        constraints: UserConstraints
    ) -> float:
        """Score Yield Optimizer strategy suitability"""

        if StrategyType.YIELD_OPTIMIZER not in constraints.allowed_strategies:
            return 0.0

        # Calculate average APY of top opportunities
        if not market.apy_opportunities:
            return 0.0

        avg_apy = sum(
            opp["estimated_apy"] for opp in market.apy_opportunities[:3]
        ) / min(3, len(market.apy_opportunities))

        apy_score = min(avg_apy / 50, 1.0)  # Normalize to 50% APY max
        liquidity_score = min(market.liquidity_usd / 1000000, 1.0)

        score = apy_score * 0.6 + liquidity_score * 0.4

        return score

    def _score_arbitrage(
        self,
        market: MarketConditions,
        constraints: UserConstraints
    ) -> float:
        """Score Arbitrage strategy suitability"""

        if StrategyType.ARBITRAGE not in constraints.allowed_strategies:
            return 0.0

        # Calculate average profit potential
        if not market.price_discrepancies:
            return 0.0

        avg_profit = sum(
            disc["profit_percent"] for disc in market.price_discrepancies[:5]
        ) / min(5, len(market.price_discrepancies))

        profit_score = min(avg_profit / 3, 1.0)  # Normalize to 3% profit
        volatility_score = min(market.volatility_index / 50, 1.0)
        liquidity_score = min(market.liquidity_usd / 2000000, 1.0)

        score = (
            profit_score * 0.5 +
            volatility_score * 0.3 +
            liquidity_score * 0.2
        )

        return score

    def _score_rebalancing(
        self,
        market: MarketConditions,
        constraints: UserConstraints
    ) -> float:
        """Score Rebalancing strategy suitability"""

        if StrategyType.REBALANCING not in constraints.allowed_strategies:
            return 0.0

        # This would need portfolio drift data
        # Simplified scoring for now
        trend_score = abs(market.trend_strength)
        liquidity_score = min(market.liquidity_usd / 1000000, 1.0)

        score = trend_score * 0.5 + liquidity_score * 0.5

        return score

    def _adjust_for_performance(
        self,
        base_score: float,
        performance: PerformanceMetrics
    ) -> float:
        """Adjust score based on recent performance"""

        if performance.win_rate < 0.5:
            base_score *= 0.8

        if performance.max_drawdown > 0.15:  # 15% drawdown threshold
            base_score *= 0.6

        if performance.sharpe_ratio < 1.0:
            base_score *= 0.9

        return base_score

    def _make_switch_decision(
        self,
        scores: Dict[StrategyType, float],
        current_strategy: StrategyType,
        market: MarketConditions
    ) -> SwitchDecision:
        """Make final switch decision"""

        best_strategy = max(scores, key=scores.get)
        best_score = scores[best_strategy]
        current_score = scores[current_strategy]

        # Same strategy
        if best_strategy == current_strategy:
            return SwitchDecision(
                should_switch=False,
                recommended_strategy=current_strategy,
                confidence=current_score,
                reason="Current strategy is optimal"
            )

        # Insufficient improvement
        improvement = best_score - current_score
        if improvement < self.SWITCH_THRESHOLD:
            return SwitchDecision(
                should_switch=False,
                recommended_strategy=current_strategy,
                confidence=current_score,
                reason=f"Insufficient improvement ({improvement:.2%})"
            )

        # Too soon to switch
        if self.last_switch_time:
            time_elapsed = time.time() - self.last_switch_time
            if time_elapsed < self.MIN_STRATEGY_DURATION:
                return SwitchDecision(
                    should_switch=False,
                    recommended_strategy=current_strategy,
                    confidence=current_score,
                    reason="Minimum strategy duration not met",
                    deferred_strategy=best_strategy
                )

        # Approve switch
        return SwitchDecision(
            should_switch=True,
            recommended_strategy=best_strategy,
            confidence=best_score,
            reason=f"Market conditions favor {best_strategy.value}",
            market_conditions=market,
            comparison={
                "current": {
                    "strategy": current_strategy.value,
                    "score": current_score
                },
                "recommended": {
                    "strategy": best_strategy.value,
                    "score": best_score
                }
            }
        )


# Global evaluator instance
strategy_evaluator = StrategyEvaluator()
```

## Integration with Agent System

```python
from src.agents.state import AgentState

async def evaluate_strategy_switch(state: AgentState) -> AgentState:
    """Evaluate and potentially switch trading strategy"""

    # Get market data
    market_conditions = MarketConditions(
        volatility_index=state["market_analysis"]["volatility_index"],
        liquidity_usd=state["market_analysis"]["total_tvl_usd"],
        trend_strength=calculate_trend_strength(state["market_analysis"]),
        sentiment=state["market_analysis"]["market_sentiment"],
        price_discrepancies=find_price_discrepancies(state),
        apy_opportunities=state.get("opportunities", [])
    )

    # Get user constraints
    user_constraints = UserConstraints(
        allowed_strategies=[
            StrategyType(s) for s in state["permissions"].get("allowed_strategies", [])
        ],
        max_trade_size=state["permissions"].get("max_trade_size", 5000),
        risk_tolerance=state["user_preferences"].get("risk_tolerance", "medium"),
        available_capital=get_available_capital(state),
        max_drawdown=state["user_preferences"].get("max_drawdown", 0.15)
    )

    # Get performance history
    performance_history = get_performance_history(state["user_id"])

    # Evaluate switch
    decision = strategy_evaluator.evaluate(
        market_conditions,
        StrategyType(state["strategy"]),
        user_constraints,
        performance_history
    )

    # Execute switch if approved
    if decision.should_switch:
        await execute_strategy_switch(state, decision)

    return state
```

## Monitoring and Logging

Track these metrics:
- Strategy switch frequency
- Switch decision accuracy (did performance improve?)
- Time spent in each strategy
- Profitability per strategy
- Reasons for switches

## Testing

```python
def test_strategy_evaluator():
    """Test strategy evaluation logic"""

    market = MarketConditions(
        volatility_index=28.5,
        liquidity_usd=2500000,
        trend_strength=0.2,
        sentiment="moderate",
        price_discrepancies=[],
        apy_opportunities=[]
    )

    constraints = UserConstraints(
        allowed_strategies=[StrategyType.DCA, StrategyType.GRID],
        max_trade_size=5000,
        risk_tolerance="medium",
        available_capital=10000,
        max_drawdown=0.15
    )

    decision = strategy_evaluator.evaluate(
        market,
        StrategyType.DCA,
        constraints,
        {}
    )

    # Grid should score higher in moderate volatility, sideways market
    assert decision.recommended_strategy == StrategyType.GRID
    assert decision.confidence > 0.7
```
