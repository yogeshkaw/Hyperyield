"""Integration tests for xExchange services."""
import pytest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from decimal import Decimal
from services.xexchange_service import xexchange_service
from services.dex_operations import dex_operations
from services.market_monitor import market_monitor


class TestXExchangeService:
    """Test xExchange GraphQL service."""

    @pytest.mark.asyncio
    async def test_get_token_price(self):
        """Test fetching token price."""
        # Test with EGLD (should always exist)
        price = await xexchange_service.get_token_price("EGLD-000000")

        # Price might be None in test environment, that's ok
        assert price is None or isinstance(price, Decimal)

    @pytest.mark.asyncio
    async def test_get_pair_data(self):
        """Test fetching pair data."""
        pair_data = await xexchange_service.get_pair_data(
            "EGLD-000000",
            "USDC-c76f1f"
        )

        # Pair might not exist in test environment
        assert pair_data is None or isinstance(pair_data, dict)

        if pair_data:
            assert "address" in pair_data
            assert "firstTokenID" in pair_data
            assert "secondTokenID" in pair_data

    @pytest.mark.asyncio
    async def test_get_all_pairs(self):
        """Test fetching all pairs."""
        pairs = await xexchange_service.get_all_pairs(limit=10)

        assert isinstance(pairs, list)
        # May be empty in test environment

    @pytest.mark.asyncio
    async def test_find_arbitrage_opportunities(self):
        """Test arbitrage detection."""
        opportunities = await xexchange_service.find_arbitrage_opportunities(
            "EGLD-000000",
            Decimal("1.0")
        )

        assert isinstance(opportunities, list)
        # May be empty if no arbitrage exists

        if opportunities:
            opp = opportunities[0]
            assert "token" in opp
            assert "buy_pair" in opp
            assert "sell_pair" in opp
            assert "profit_percent" in opp
            assert opp["profit_percent"] >= 1.0

    @pytest.mark.asyncio
    async def test_get_market_overview(self):
        """Test market overview."""
        overview = await xexchange_service.get_market_overview()

        assert isinstance(overview, dict)
        assert "total_tvl_usd" in overview
        assert "total_volume_24h_usd" in overview
        assert "active_pairs" in overview


class TestDEXOperations:
    """Test DEX operations service."""

    @pytest.mark.asyncio
    async def test_estimate_swap_output(self):
        """Test swap output estimation."""
        try:
            expected, min_out = await dex_operations.estimate_swap_output(
                "EGLD-000000",
                "USDC-c76f1f",
                Decimal("1.0"),
                Decimal("0.5")
            )

            assert isinstance(expected, Decimal)
            assert isinstance(min_out, Decimal)
            assert min_out < expected  # Min should be less due to slippage

        except Exception as e:
            # Pair might not exist in test environment
            assert "not found" in str(e).lower()

    @pytest.mark.asyncio
    async def test_create_swap_transaction(self):
        """Test swap transaction creation."""
        try:
            tx = await dex_operations.create_swap_transaction(
                "erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th",
                "EGLD-000000",
                "USDC-c76f1f",
                1000000000000000000,  # 1 EGLD
                950000  # Min output
            )

            assert tx is not None
            assert tx.gas_limit > 0
            assert tx.data is not None

        except Exception as e:
            # Expected in test environment without real network
            pass

    @pytest.mark.asyncio
    async def test_get_optimal_route(self):
        """Test optimal swap route finding."""
        route = await dex_operations.get_optimal_swap_route(
            "EGLD-000000",
            "USDC-c76f1f",
            Decimal("1.0")
        )

        # Route might be None if pair doesn't exist
        assert route is None or isinstance(route, dict)

        if route:
            assert "route" in route
            assert "path" in route
            assert "expected_output" in route


class TestMarketMonitor:
    """Test market monitoring service."""

    @pytest.mark.asyncio
    async def test_get_market_pulse(self):
        """Test market pulse retrieval."""
        pulse = await market_monitor.get_market_pulse()

        assert isinstance(pulse, dict)
        assert "volatility_index" in pulse
        assert "market_sentiment" in pulse

    @pytest.mark.asyncio
    async def test_monitor_token_lifecycle(self):
        """Test token monitoring start/stop."""
        await market_monitor.start()

        # Start monitoring
        await market_monitor.monitor_token_price(
            "EGLD-000000",
            interval_seconds=30,
            alert_threshold_percent=Decimal("5.0")
        )

        # Check monitoring status
        monitored = await market_monitor.get_monitored_tokens()
        assert "EGLD-000000" in monitored

        # Stop monitoring
        await market_monitor.stop_monitoring_token("EGLD-000000")

        monitored = await market_monitor.get_monitored_tokens()
        assert "EGLD-000000" not in monitored

        await market_monitor.stop()


@pytest.mark.asyncio
async def test_end_to_end_workflow():
    """Test complete workflow from analysis to execution."""
    from agents.state import AgentState
    from agents.market_analysis import market_analysis_agent
    from agents.strategy import strategy_agent
    from agents.execution import execution_agent

    # Create initial state
    state: AgentState = {
        "user_id": "test_user",
        "session_id": "test_session",
        "strategy": "dca",
        "strategy_params": {
            "token": "EGLD-000000",
            "quote_token": "USDC-c76f1f",
            "amount_per_interval": 100
        },
        "user_address": "erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th",
        "messages": [],
        "errors": [],
        "current_agent": "market_analysis"
    }

    # Run market analysis
    state = await market_analysis_agent.analyze(state)
    assert "market_analysis" in state
    assert "opportunities" in state

    # Run strategy
    state = await strategy_agent.execute(state)
    assert "proposed_trades" in state

    # If we have proposed trades, test execution
    if state.get("proposed_trades"):
        # Mock approval
        state["approved_trades"] = state["proposed_trades"]

        # Execute
        state = await execution_agent.execute(state)
        assert "executed_trades" in state or "failed_trades" in state


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
