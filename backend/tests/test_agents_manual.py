"""Manual test script for AI Agent system - Run without pytest."""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agents.workflow import run_agent_workflow, create_initial_state
from src.agents.market_analysis import market_analysis_agent
from src.agents.strategy import strategy_agent
from src.agents.risk_management import risk_management_agent
import structlog

logger = structlog.get_logger()


async def test_market_analysis_dca():
    """Test market analysis for DCA strategy."""
    print("\n" + "="*60)
    print("TEST: Market Analysis - DCA Strategy")
    print("="*60)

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

    print(f"✓ Current agent: {result['current_agent']}")
    print(f"✓ Market sentiment: {result.get('market_analysis', {}).get('market_sentiment', 'N/A')}")
    print(f"✓ Opportunities found: {len(result['opportunities'])}")
    print(f"✓ Messages: {len(result['messages'])}")

    assert result["current_agent"] == "market_analysis"
    assert "market_analysis" in result
    print("\n✅ PASS: Market Analysis DCA\n")


async def test_strategy_grid():
    """Test grid trading strategy."""
    print("\n" + "="*60)
    print("TEST: Strategy Agent - Grid Trading")
    print("="*60)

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

    # Run market analysis first
    state = await market_analysis_agent.analyze(state)
    print(f"✓ Market analysis complete, opportunities: {len(state['opportunities'])}")

    # Run strategy
    result = await strategy_agent.execute(state)

    print(f"✓ Current agent: {result['current_agent']}")
    print(f"✓ Proposed trades: {len(result['proposed_trades'])}")

    if result['proposed_trades']:
        print(f"\n  Trade examples:")
        for trade in result['proposed_trades'][:3]:
            print(f"    - {trade['order_type'].upper()}: {trade['amount']:.2f} at ${trade['target_price']:.4f}")

    assert result["current_agent"] == "strategy"
    print("\n✅ PASS: Grid Trading Strategy\n")


async def test_risk_validation():
    """Test risk management validation."""
    print("\n" + "="*60)
    print("TEST: Risk Management - Trade Validation")
    print("="*60)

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

    # Add test trades - one safe, one oversized
    state["proposed_trades"] = [
        {
            "action": "swap",
            "from_token": "USDC",
            "to_token": "EGLD",
            "amount": 100,  # Safe
            "dex": "xExchange",
            "shard": 0
        },
        {
            "action": "swap",
            "from_token": "USDC",
            "to_token": "EGLD",
            "amount": 1000,  # Exceeds max_trade_size
            "dex": "xExchange",
            "shard": 0
        }
    ]

    result = await risk_management_agent.validate(state)

    print(f"✓ Current agent: {result['current_agent']}")
    print(f"✓ Approved trades: {len(result['approved_trades'])}")
    print(f"✓ Rejected trades: {len(result['rejected_trades'])}")

    if result['rejected_trades']:
        print(f"\n  Rejection reasons:")
        for trade in result['rejected_trades']:
            print(f"    - ${trade['amount']}: {trade['rejection_reason']}")

    assert result["current_agent"] == "risk_management"
    assert len(result["rejected_trades"]) > 0, "Should reject oversized trade"
    print("\n✅ PASS: Risk Management Validation\n")


async def test_complete_workflow():
    """Test complete DCA workflow."""
    print("\n" + "="*60)
    print("TEST: Complete Workflow - DCA Strategy")
    print("="*60)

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

    print(f"✓ Workflow status: {final_state['workflow_status']}")
    print(f"✓ Strategy: {final_state['strategy']}")
    print(f"✓ Opportunities found: {len(final_state.get('opportunities', []))}")
    print(f"✓ Proposed trades: {len(final_state.get('proposed_trades', []))}")
    print(f"✓ Approved trades: {len(final_state.get('approved_trades', []))}")
    print(f"✓ Executed trades: {len(final_state.get('executed_trades', []))}")
    print(f"✓ Agent messages: {len(final_state.get('messages', []))}")

    print(f"\n  Agent Communication Flow:")
    for msg in final_state.get('messages', []):
        print(f"    [{msg['from_agent']}]: {msg['content']}")

    assert final_state["workflow_status"] == "completed"
    assert final_state["user_id"] == "test_user"
    print("\n✅ PASS: Complete Workflow\n")


async def test_arbitrage_workflow():
    """Test arbitrage workflow."""
    print("\n" + "="*60)
    print("TEST: Complete Workflow - Arbitrage Strategy")
    print("="*60)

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
            "min_profit_percent": 0.5,
            "max_trade_size": 500
        }
    )

    print(f"✓ Workflow status: {final_state['workflow_status']}")
    print(f"✓ Strategy: {final_state['strategy']}")
    print(f"✓ Arbitrage opportunities: {len(final_state.get('opportunities', []))}")
    print(f"✓ Proposed arbitrage trades: {len(final_state.get('proposed_trades', []))}")

    if final_state.get('opportunities'):
        print(f"\n  Top arbitrage opportunities:")
        for opp in final_state['opportunities'][:3]:
            print(f"    - {opp.get('token')}: {opp.get('profit_percent', 0):.2f}% profit")

    assert final_state["workflow_status"] == "completed"
    print("\n✅ PASS: Arbitrage Workflow\n")


async def main():
    """Run all manual tests."""
    print("\n" + "="*60)
    print("AI AGENT SYSTEM - MANUAL TEST SUITE")
    print("="*60)

    tests = [
        ("Market Analysis - DCA", test_market_analysis_dca),
        ("Strategy - Grid Trading", test_strategy_grid),
        ("Risk Management", test_risk_validation),
        ("Complete Workflow - DCA", test_complete_workflow),
        ("Complete Workflow - Arbitrage", test_arbitrage_workflow),
    ]

    passed = 0
    failed = 0
    errors = []

    for test_name, test_func in tests:
        try:
            await test_func()
            passed += 1
        except Exception as e:
            failed += 1
            errors.append((test_name, str(e)))
            print(f"\n❌ FAIL: {test_name}")
            print(f"   Error: {e}\n")

    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Total tests: {len(tests)}")
    print(f"Passed: {passed} ✅")
    print(f"Failed: {failed} ❌")

    if errors:
        print(f"\n❌ Failed Tests:")
        for test_name, error in errors:
            print(f"  - {test_name}: {error}")
    else:
        print(f"\n🎉 All tests passed!")

    print("="*60 + "\n")

    return failed == 0


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
