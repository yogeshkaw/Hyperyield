"""Tests for real-time monitoring service."""
import pytest
import asyncio
from datetime import datetime, timedelta
from decimal import Decimal

from src.services.realtime_monitor import RealtimeMonitor
from src.services.vc_validator import VCValidator


@pytest.fixture
def realtime_monitor():
    """Create realtime monitor instance."""
    return RealtimeMonitor()


@pytest.fixture
def vc_validator():
    """Create VC validator instance."""
    return VCValidator()


@pytest.fixture
def sample_permissions():
    """Create sample permission constraints."""
    return {
        "max_trade_size": 5000,
        "max_daily_volume": 50000,
        "daily_volume_used": 10000,
        "allowed_protocols": ["xExchange", "JewelSwap"],
        "allowed_actions": ["swap", "add_liquidity"],
        "allowed_tokens": ["EGLD-000000", "USDC-c76f1f", "MEX-455c57"],
        "expires_at": (datetime.utcnow() + timedelta(days=30)).isoformat(),
        "revoked": False
    }


@pytest.fixture
def sample_strategy_params():
    """Create sample strategy parameters."""
    return {
        "tokens": ["EGLD-000000", "MEX-455c57"],
        "min_profit_percent": 1.0,
        "interval_hours": 24,
        "amount_per_interval": 100
    }


class TestRealtimeMonitor:
    """Test real-time monitoring functionality."""

    @pytest.mark.asyncio
    async def test_start_stop_monitoring(
        self,
        realtime_monitor,
        sample_permissions,
        sample_strategy_params
    ):
        """Test starting and stopping monitoring."""
        # Mock workflow callback
        async def mock_callback(**kwargs):
            return {"status": "success"}

        # Start monitoring
        await realtime_monitor.start_monitoring(
            user_id="test_user",
            permission_id="test_perm",
            permissions=sample_permissions,
            strategy="arbitrage",
            strategy_params=sample_strategy_params,
            workflow_callback=mock_callback
        )

        assert realtime_monitor.is_running is True

        # Let it run for a bit
        await asyncio.sleep(0.5)

        # Stop monitoring
        stats = await realtime_monitor.stop_monitoring()

        assert realtime_monitor.is_running is False
        assert "iterations" in stats
        assert "started_at" in stats

    @pytest.mark.asyncio
    async def test_vc_validity_check(
        self,
        realtime_monitor,
        sample_permissions
    ):
        """Test VC validity checking."""
        # Valid permission
        is_valid = await realtime_monitor._check_vc_validity(
            "test_perm",
            sample_permissions
        )
        assert is_valid is True

        # Expired permission
        expired_permissions = sample_permissions.copy()
        expired_permissions["expires_at"] = (datetime.utcnow() - timedelta(days=1)).isoformat()

        is_valid = await realtime_monitor._check_vc_validity(
            "test_perm",
            expired_permissions
        )
        assert is_valid is False

        # Revoked permission
        revoked_permissions = sample_permissions.copy()
        revoked_permissions["revoked"] = True

        is_valid = await realtime_monitor._check_vc_validity(
            "test_perm",
            revoked_permissions
        )
        assert is_valid is False

    @pytest.mark.asyncio
    async def test_dca_opportunity_check(
        self,
        realtime_monitor,
        sample_strategy_params
    ):
        """Test DCA opportunity detection."""
        # No last execution - should trigger
        opportunity = await realtime_monitor._check_dca_opportunity(
            sample_strategy_params
        )

        assert opportunity is not None
        assert opportunity["type"] == "dca"

        # Recent execution - should not trigger
        params_with_recent = sample_strategy_params.copy()
        params_with_recent["last_execution"] = datetime.utcnow().isoformat()
        params_with_recent["interval_hours"] = 24

        opportunity = await realtime_monitor._check_dca_opportunity(
            params_with_recent
        )

        assert opportunity is None

    @pytest.mark.asyncio
    async def test_monitoring_statistics(self, realtime_monitor):
        """Test monitoring statistics tracking."""
        stats = realtime_monitor.get_stats()

        assert "iterations" in stats
        assert "opportunities_detected" in stats
        assert "workflows_triggered" in stats
        assert "errors" in stats


class TestVCValidator:
    """Test VC validator functionality."""

    @pytest.mark.asyncio
    async def test_validate_vc_valid(
        self,
        vc_validator,
        sample_permissions
    ):
        """Test validation with valid VC."""
        result = await vc_validator.validate_vc(
            "test_perm",
            sample_permissions
        )

        assert result["valid"] is True
        assert len(result["errors"]) == 0

    @pytest.mark.asyncio
    async def test_validate_vc_expired(
        self,
        vc_validator,
        sample_permissions
    ):
        """Test validation with expired VC."""
        expired_permissions = sample_permissions.copy()
        expired_permissions["expires_at"] = (datetime.utcnow() - timedelta(days=1)).isoformat()

        result = await vc_validator.validate_vc(
            "test_perm",
            expired_permissions
        )

        assert result["valid"] is False
        assert len(result["errors"]) > 0
        assert "expired" in result["errors"][0].lower()

    @pytest.mark.asyncio
    async def test_validate_vc_revoked(
        self,
        vc_validator,
        sample_permissions
    ):
        """Test validation with revoked VC."""
        revoked_permissions = sample_permissions.copy()
        revoked_permissions["revoked"] = True
        revoked_permissions["revoked_reason"] = "User requested"

        result = await vc_validator.validate_vc(
            "test_perm",
            revoked_permissions
        )

        assert result["valid"] is False
        assert len(result["errors"]) > 0
        assert "revoked" in result["errors"][0].lower()

    @pytest.mark.asyncio
    async def test_validate_vc_volume_limit(
        self,
        vc_validator,
        sample_permissions
    ):
        """Test validation with volume limit exceeded."""
        exceeded_permissions = sample_permissions.copy()
        exceeded_permissions["daily_volume_used"] = 60000  # Exceeds max of 50000

        result = await vc_validator.validate_vc(
            "test_perm",
            exceeded_permissions
        )

        assert result["valid"] is False
        assert len(result["errors"]) > 0
        assert "volume" in result["errors"][0].lower()

    def test_validate_trade_constraints(
        self,
        vc_validator,
        sample_permissions
    ):
        """Test trade constraint validation."""
        # Valid trade
        valid_trade = {
            "action": "swap",
            "from_token": "USDC-c76f1f",
            "to_token": "EGLD-000000",
            "amount": 1000,
            "dex": "xExchange"
        }

        result = vc_validator.validate_trade_constraints(
            valid_trade,
            sample_permissions
        )

        assert result["valid"] is True
        assert len(result["violations"]) == 0

        # Trade size too large
        large_trade = valid_trade.copy()
        large_trade["amount"] = 10000  # Exceeds max of 5000

        result = vc_validator.validate_trade_constraints(
            large_trade,
            sample_permissions
        )

        assert result["valid"] is False
        assert len(result["violations"]) > 0

        # Disallowed protocol
        wrong_protocol = valid_trade.copy()
        wrong_protocol["dex"] = "UnknownDEX"

        result = vc_validator.validate_trade_constraints(
            wrong_protocol,
            sample_permissions
        )

        assert result["valid"] is False
        assert len(result["violations"]) > 0


@pytest.mark.asyncio
async def test_continuous_monitoring_flow(
    realtime_monitor,
    sample_permissions,
    sample_strategy_params
):
    """Test complete monitoring flow."""
    workflow_calls = []

    async def mock_workflow_callback(**kwargs):
        workflow_calls.append(kwargs)
        return {"status": "success"}

    # Start monitoring
    await realtime_monitor.start_monitoring(
        user_id="test_user",
        permission_id="test_perm",
        permissions=sample_permissions,
        strategy="dca",
        strategy_params=sample_strategy_params,
        workflow_callback=mock_workflow_callback
    )

    # Wait for at least one iteration
    await asyncio.sleep(1)

    # Stop monitoring
    stats = await realtime_monitor.stop_monitoring()

    # Verify
    assert stats["iterations"] >= 1
    assert realtime_monitor.is_running is False
