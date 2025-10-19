"""Integration tests for multi-agent trading system.

Run with:
    pytest tests/test_agent_system_integration.py -v
"""
import pytest
import asyncio
from datetime import datetime

from src.services.agent_status import (
    agent_status_tracker,
    AgentType,
    ActivityType
)
from src.services.agent_orchestrator import (
    agent_orchestrator,
    OrchestratorEvent
)
from src.services.strategy_switcher import (
    strategy_switcher,
    SwitchTrigger
)


@pytest.mark.asyncio
async def test_agent_status_tracker():
    """Test agent status tracker functionality."""
    session_id = "test-session-1"

    # Register session
    agent_status_tracker.register_session(
        session_id=session_id,
        user_id="test-user",
        strategy="dca",
        metadata={"test": True}
    )

    # Log activities
    agent_status_tracker.log_thinking(
        session_id=session_id,
        agent_type=AgentType.MARKET_ANALYSIS,
        thought="Analyzing market conditions",
        reasoning={"volatility": 25.3}
    )

    agent_status_tracker.log_decision(
        session_id=session_id,
        agent_type=AgentType.STRATEGY,
        decision="Proposed 3 trades",
        decision_data={"trades_count": 3}
    )

    # Get activities
    activities = agent_status_tracker.get_session_activities(
        session_id=session_id,
        limit=10
    )

    assert len(activities) == 2
    assert activities[0]["agent_type"] == "strategy"
    assert activities[1]["agent_type"] == "market_analysis"

    # Get session summary
    summary = agent_status_tracker.get_session_summary(session_id)
    assert summary["session_id"] == session_id
    assert summary["total_activities"] == 2
    assert "agent_statuses" in summary

    # Get agent status
    status = agent_status_tracker.get_agent_status(
        session_id=session_id,
        agent_type=AgentType.MARKET_ANALYSIS
    )
    assert status["agent_type"] == "market_analysis"
    assert status["activities_count"] == 1

    # Close session
    agent_status_tracker.close_session(session_id)

    print("✅ Agent status tracker tests passed")


@pytest.mark.asyncio
async def test_orchestrator_events():
    """Test agent orchestrator event system."""
    events_received = []

    async def event_listener(event_data):
        events_received.append(event_data)

    # Register listener
    agent_orchestrator.add_event_listener(
        OrchestratorEvent.AGENT_THINKING,
        event_listener
    )

    # Simulate event emission
    await agent_orchestrator._emit_event(
        session_id="test-session-2",
        event_type=OrchestratorEvent.AGENT_THINKING,
        data={
            "agent": "market_analysis",
            "thought": "Test thought"
        }
    )

    # Wait for async processing
    await asyncio.sleep(0.1)

    assert len(events_received) == 1
    assert events_received[0]["event_type"] == "agent_thinking"
    assert events_received[0]["session_id"] == "test-session-2"

    print("✅ Orchestrator event tests passed")


@pytest.mark.asyncio
async def test_strategy_switcher():
    """Test strategy switcher functionality."""
    session_id = "test-session-3"

    # Record some trades
    strategy_switcher.record_trade(
        session_id=session_id,
        strategy="dca",
        pnl=10.5,
        volume=100.0
    )

    strategy_switcher.record_trade(
        session_id=session_id,
        strategy="dca",
        pnl=-5.2,
        volume=50.0
    )

    strategy_switcher.record_trade(
        session_id=session_id,
        strategy="dca",
        pnl=15.8,
        volume=150.0
    )

    # Record a switch
    strategy_switcher.record_switch(
        session_id=session_id,
        old_strategy="dca",
        new_strategy="arbitrage",
        trigger=SwitchTrigger.VOLATILITY_THRESHOLD,
        reasoning=["High volatility detected"]
    )

    # Get switch history
    history = strategy_switcher.get_switch_history(session_id)
    assert len(history) == 1
    assert history[0]["old_strategy"] == "dca"
    assert history[0]["new_strategy"] == "arbitrage"
    assert history[0]["trigger"] == "volatility_threshold"

    # Evaluate strategy switch
    decision = await strategy_switcher.evaluate_strategy_switch(
        session_id=session_id,
        current_strategy="dca",
        risk_level="medium"
    )

    assert decision.current_strategy == "dca"
    assert isinstance(decision.should_switch, bool)
    assert isinstance(decision.reasoning, list)
    assert isinstance(decision.metrics, dict)

    print("✅ Strategy switcher tests passed")


@pytest.mark.asyncio
async def test_orchestrator_metrics():
    """Test orchestrator metrics tracking."""
    # Get metrics
    metrics = agent_orchestrator.get_agent_metrics()
    assert isinstance(metrics, dict)

    # Get active sessions
    sessions = agent_orchestrator.get_active_sessions()
    assert isinstance(sessions, list)

    print("✅ Orchestrator metrics tests passed")


@pytest.mark.asyncio
async def test_agent_status_global_stats():
    """Test global statistics."""
    stats = agent_status_tracker.get_global_stats()

    assert "total_sessions" in stats
    assert "active_sessions" in stats
    assert "total_activities" in stats
    assert "total_errors" in stats

    print("✅ Global stats tests passed")


def test_strategy_volatility_thresholds():
    """Test strategy volatility threshold checks."""
    # Test DCA in optimal range
    result = strategy_switcher._check_volatility_threshold("dca", 15.0)
    assert result["should_switch"] is False

    # Test DCA outside range (high volatility)
    result = strategy_switcher._check_volatility_threshold("dca", 45.0)
    assert result["should_switch"] is True

    # Test arbitrage in optimal range
    result = strategy_switcher._check_volatility_threshold("arbitrage", 30.0)
    assert result["should_switch"] is False

    print("✅ Volatility threshold tests passed")


def test_strategy_market_regime():
    """Test market regime determination."""
    # Test stable market
    market_pulse = {
        "volatility_index": 10,
        "market_sentiment": "stable"
    }
    regime = strategy_switcher._determine_market_regime(market_pulse)
    assert regime.value == "stable"

    # Test volatile market
    market_pulse = {
        "volatility_index": 50,
        "market_sentiment": "moderate"
    }
    regime = strategy_switcher._determine_market_regime(market_pulse)
    assert regime.value == "volatile"

    # Test crisis
    market_pulse = {
        "volatility_index": 70,
        "market_sentiment": "highly_volatile"
    }
    regime = strategy_switcher._determine_market_regime(market_pulse)
    assert regime.value == "crisis"

    print("✅ Market regime tests passed")


@pytest.mark.asyncio
async def test_full_workflow_integration():
    """Test full workflow with all components."""
    session_id = "test-full-workflow"

    # 1. Register session with status tracker
    agent_status_tracker.register_session(
        session_id=session_id,
        user_id="test-user",
        strategy="grid",
        metadata={"integration_test": True}
    )

    # 2. Simulate agent workflow
    for agent_type in [AgentType.MARKET_ANALYSIS, AgentType.STRATEGY,
                       AgentType.RISK_MANAGEMENT, AgentType.EXECUTION]:

        # Log thinking
        agent_status_tracker.log_thinking(
            session_id=session_id,
            agent_type=agent_type,
            thought=f"Processing {agent_type.value} phase"
        )

        # Update status
        agent_status_tracker.update_status(
            session_id=session_id,
            agent_type=agent_type,
            status="working"
        )

        # Simulate work
        await asyncio.sleep(0.1)

        # Log decision
        agent_status_tracker.log_decision(
            session_id=session_id,
            agent_type=agent_type,
            decision=f"{agent_type.value} phase completed"
        )

        # Update metrics
        agent_status_tracker.update_metrics(
            session_id=session_id,
            agent_type=agent_type,
            metrics={"execution_time": 0.1}
        )

    # 3. Record trades
    for i in range(3):
        strategy_switcher.record_trade(
            session_id=session_id,
            strategy="grid",
            pnl=5.0 + i,
            volume=100.0
        )

    # 4. Evaluate strategy switch
    decision = await strategy_switcher.evaluate_strategy_switch(
        session_id=session_id,
        current_strategy="grid",
        risk_level="medium"
    )

    # 5. Get comprehensive summary
    summary = agent_status_tracker.get_session_summary(session_id)

    # Assertions
    assert summary["total_activities"] >= 8  # 4 thinking + 4 decisions
    assert len(summary["agent_statuses"]) == 4
    assert decision.current_strategy == "grid"

    # 6. Close session
    agent_status_tracker.close_session(session_id)

    print("✅ Full workflow integration test passed")


if __name__ == "__main__":
    # Run tests
    asyncio.run(test_agent_status_tracker())
    asyncio.run(test_orchestrator_events())
    asyncio.run(test_strategy_switcher())
    asyncio.run(test_orchestrator_metrics())
    asyncio.run(test_agent_status_global_stats())
    test_strategy_volatility_thresholds()
    test_strategy_market_regime()
    asyncio.run(test_full_workflow_integration())

    print("\n✅ All integration tests passed!")
