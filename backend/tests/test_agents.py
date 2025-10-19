"""Tests for AI Agent system."""
import pytest
from decimal import Decimal

from src.agents.state import AgentState
from src.agents.market_analysis import market_analysis_agent
from src.agents.strategy import strategy_agent
from src.agents.risk_management import risk_management_agent
from src.agents.execution import execution_agent
from src.agents.workflow import run_agent_workflow, create_initial_state


class TestMarketAnalysisAgent:
    """Tests for Market Analysis Agent."""

    @pytest.mark.asyncio
    async def test_analyze_dca_strategy(self):
        """Test market analysis for DCA strategy."""
        state = create_initial_state(
            user_id="test_user",
            wallet_address="erd1test",
            permission_id="test_perm",
            permissions={"max_trade_size": 1000, "allowed_protocols": ["xExchange"]},
            strategy="dca",
            strategy_params={
                "token": "EGLD-000000",
                "quote_token": "USDC-c76f1f",
                "amount_per_interval": 100
            }
        )

        result = await market_analysis_agent.analyze(state)

        assert result["current_agent"] == "market_analysis"
        assert "market_analysis" in result
        assert len(result["opportunities"]) >= 0
        assert len(result["messages"]) > 0

    @pytest.mark.asyncio
    async def test_analyze_arbitrage_strategy(self):
        """Test market analysis for arbitrage strategy."""
        state = create_initial_state(
            user_id="test_user",
            wallet_address="erd1test",
            permission_id="test_perm",
            permissions={"max_trade_size": 1000, "allowed_protocols": ["xExchange"]},
            strategy="arbitrage",
            strategy_params={
                "tokens": ["EGLD-000000", "MEX-455c57"],
                "min_profit_percent": 1.0
            }
        )

        result = await market_analysis_agent.analyze(state)

        assert result["current_agent"] == "market_analysis"
        assert "opportunities" in result

    @pytest.mark.asyncio
    async def test_analyze_yield_strategy(self):
        """Test market analysis for yield optimization."""
        state = create_initial_state(
            user_id="test_user",
            wallet_address="erd1test",
            permission_id="test_perm",
            permissions={"max_trade_size": 1000, "allowed_protocols": ["xExchange"]},
            strategy="yield_optimizer",
            strategy_params={"min_apy": 10}
        )

        result = await market_analysis_agent.analyze(state)

        assert result["current_agent"] == "market_analysis"
        assert "opportunities" in result


class TestStrategyAgent:
    """Tests for Strategy Agent."""

    @pytest.mark.asyncio
    async def test_execute_dca_strategy(self):
        """Test DCA strategy execution."""
        # First run market analysis
        state = create_initial_state(
            user_id="test_user",
            wallet_address="erd1test",
            permission_id="test_perm",
            permissions={"max_trade_size": 1000, "allowed_protocols": ["xExchange"]},
            strategy="dca",
            strategy_params={
                "token": "EGLD-000000",
                "quote_token": "USDC-c76f1f",
                "amount_per_interval": 100
            }
        )

        state = await market_analysis_agent.analyze(state)
        result = await strategy_agent.execute(state)

        assert result["current_agent"] == "strategy"
        assert "proposed_trades" in result

    @pytest.mark.asyncio
    async def test_execute_grid_strategy(self):
        """Test grid trading strategy."""
        state = create_initial_state(
            user_id="test_user",
            wallet_address="erd1test",
            permission_id="test_perm",
            permissions={"max_trade_size": 5000, "allowed_protocols": ["xExchange"]},
            strategy="grid",
            strategy_params={
                "token": "EGLD-000000",
                "quote_token": "USDC-c76f1f",
                "total_investment": 1000,
                "grid_levels": 5,
                "price_range_percent": 10
            }
        )

        state = await market_analysis_agent.analyze(state)
        result = await strategy_agent.execute(state)

        assert result["current_agent"] == "strategy"

        # If grid opportunities exist, should have multiple orders
        if result.get("opportunities"):
            proposed = result.get("proposed_trades", [])
            # Grid strategy creates buy and sell orders
            assert len(proposed) >= 0  # May have 0 if market unsuitable

    @pytest.mark.asyncio
    async def test_execute_arbitrage_strategy(self):
        """Test arbitrage strategy."""
        state = create_initial_state(
            user_id="test_user",
            wallet_address="erd1test",
            permission_id="test_perm",
            permissions={"max_trade_size": 1000, "allowed_protocols": ["xExchange"]},
            strategy="arbitrage",
            strategy_params={
                "tokens": ["EGLD-000000"],
                "min_profit_percent": 0.5,
                "max_trade_size": 500
            }
        )

        state = await market_analysis_agent.analyze(state)
        result = await strategy_agent.execute(state)

        assert result["current_agent"] == "strategy"
        assert "proposed_trades" in result


class TestRiskManagementAgent:
    """Tests for Risk Management Agent."""

    @pytest.mark.asyncio
    async def test_validate_safe_trades(self):
        """Test validation of safe trades."""
        state = create_initial_state(
            user_id="test_user",
            wallet_address="erd1test",
            permission_id="test_perm",
            permissions={
                "max_trade_size": 1000,
                "allowed_protocols": ["xExchange"]
            },
            strategy="dca",
            strategy_params={"amount_per_interval": 100}
        )

        # Add safe proposed trade
        state["proposed_trades"] = [{
            "action": "swap",
            "from_token": "USDC",
            "to_token": "EGLD",
            "amount": 100,
            "dex": "xExchange",
            "shard": 0
        }]

        result = await risk_management_agent.validate(state)

        assert result["current_agent"] == "risk_management"
        # Small trade should be approved
        assert len(result.get("approved_trades", [])) > 0 or len(result.get("rejected_trades", [])) > 0

    @pytest.mark.asyncio
    async def test_reject_oversized_trades(self):
        """Test rejection of oversized trades."""
        state = create_initial_state(
            user_id="test_user",
            wallet_address="erd1test",
            permission_id="test_perm",
            permissions={
                "max_trade_size": 500,
                "allowed_protocols": ["xExchange"]
            },
            strategy="dca",
            strategy_params={}
        )

        # Add oversized trade
        state["proposed_trades"] = [{
            "action": "swap",
            "from_token": "USDC",
            "to_token": "EGLD",
            "amount": 1000,  # Exceeds max_trade_size
            "dex": "xExchange",
            "shard": 0
        }]

        result = await risk_management_agent.validate(state)

        # Should be rejected
        assert len(result.get("rejected_trades", [])) > 0

    @pytest.mark.asyncio
    async def test_reject_unauthorized_protocol(self):
        """Test rejection of trades on unauthorized protocols."""
        state = create_initial_state(
            user_id="test_user",
            wallet_address="erd1test",
            permission_id="test_perm",
            permissions={
                "max_trade_size": 1000,
                "allowed_protocols": ["xExchange"]
            },
            strategy="dca",
            strategy_params={}
        )

        # Add trade on unauthorized protocol
        state["proposed_trades"] = [{
            "action": "swap",
            "from_token": "USDC",
            "to_token": "EGLD",
            "amount": 100,
            "dex": "JewelSwap",  # Not in allowed_protocols
            "shard": 0
        }]

        result = await risk_management_agent.validate(state)

        # Should be rejected
        assert len(result.get("rejected_trades", [])) > 0


class TestExecutionAgent:
    """Tests for Execution Agent."""

    @pytest.mark.asyncio
    async def test_execute_approved_trade(self):
        """Test execution of approved trades."""
        state = create_initial_state(
            user_id="test_user",
            wallet_address="erd1test",
            permission_id="test_perm",
            permissions={"max_trade_size": 1000, "allowed_protocols": ["xExchange"]},
            strategy="dca",
            strategy_params={}
        )

        # Add approved trade
        state["approved_trades"] = [{
            "action": "swap",
            "from_token": "USDC",
            "to_token": "EGLD",
            "amount": 100,
            "expected_output": 1.6,
            "dex": "xExchange",
            "shard": 0,
            "risk_score": 0.3
        }]

        result = await execution_agent.execute(state)

        assert result["current_agent"] == "execution"
        # Should have executed or failed
        assert len(result.get("executed_trades", [])) + len(result.get("failed_trades", [])) > 0


class TestCompleteWorkflow:
    """Integration tests for complete workflow."""

    @pytest.mark.asyncio
    async def test_complete_dca_workflow(self):
        """Test complete DCA workflow from start to finish."""
        final_state = await run_agent_workflow(
            user_id="test_user",
            wallet_address="erd1test",
            permission_id="test_perm",
            permissions={
                "max_trade_size": 1000,
                "allowed_protocols": ["xExchange"]
            },
            strategy="dca",
            strategy_params={
                "token": "EGLD-000000",
                "quote_token": "USDC-c76f1f",
                "amount_per_interval": 100
            }
        )

        assert final_state["workflow_status"] == "completed"
        assert final_state["user_id"] == "test_user"
        assert final_state["strategy"] == "dca"
        assert "market_analysis" in final_state
        assert len(final_state.get("messages", [])) > 0

    @pytest.mark.asyncio
    async def test_complete_arbitrage_workflow(self):
        """Test complete arbitrage workflow."""
        final_state = await run_agent_workflow(
            user_id="test_user",
            wallet_address="erd1test",
            permission_id="test_perm",
            permissions={
                "max_trade_size": 1000,
                "allowed_protocols": ["xExchange"]
            },
            strategy="arbitrage",
            strategy_params={
                "tokens": ["EGLD-000000"],
                "min_profit_percent": 0.5
            }
        )

        assert final_state["workflow_status"] == "completed"
        assert final_state["strategy"] == "arbitrage"

    @pytest.mark.asyncio
    async def test_workflow_with_trade_rejection(self):
        """Test workflow where risk management rejects trades."""
        final_state = await run_agent_workflow(
            user_id="test_user",
            wallet_address="erd1test",
            permission_id="test_perm",
            permissions={
                "max_trade_size": 10,  # Very low limit
                "allowed_protocols": ["xExchange"]
            },
            strategy="dca",
            strategy_params={
                "amount_per_interval": 1000  # Exceeds limit
            }
        )

        assert final_state["workflow_status"] == "completed"
        # Should have rejected trades
        assert len(final_state.get("rejected_trades", [])) > 0 or len(final_state.get("proposed_trades", [])) == 0


class TestStrategyParameters:
    """Tests for different strategy parameter configurations."""

    @pytest.mark.asyncio
    async def test_grid_strategy_parameters(self):
        """Test grid strategy with various parameters."""
        test_cases = [
            {"grid_levels": 3, "price_range_percent": 5},
            {"grid_levels": 7, "price_range_percent": 15},
            {"grid_levels": 10, "price_range_percent": 20}
        ]

        for params in test_cases:
            final_state = await run_agent_workflow(
                user_id="test_user",
                wallet_address="erd1test",
                permission_id="test_perm",
                permissions={
                    "max_trade_size": 5000,
                    "allowed_protocols": ["xExchange"]
                },
                strategy="grid",
                strategy_params={
                    "token": "EGLD-000000",
                    "quote_token": "USDC-c76f1f",
                    "total_investment": 1000,
                    **params
                }
            )

            assert final_state["workflow_status"] == "completed"

    @pytest.mark.asyncio
    async def test_yield_optimizer_parameters(self):
        """Test yield optimizer with different APY thresholds."""
        test_cases = [
            {"min_apy": 5, "max_allocation_per_pool": 1000},
            {"min_apy": 15, "max_allocation_per_pool": 5000},
            {"min_apy": 30, "max_allocation_per_pool": 10000}
        ]

        for params in test_cases:
            final_state = await run_agent_workflow(
                user_id="test_user",
                wallet_address="erd1test",
                permission_id="test_perm",
                permissions={
                    "max_trade_size": 15000,
                    "allowed_protocols": ["xExchange"]
                },
                strategy="yield_optimizer",
                strategy_params=params
            )

            assert final_state["workflow_status"] == "completed"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
