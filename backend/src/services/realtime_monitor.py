"""Real-time Market Monitoring Service.

Continuous monitoring of market conditions with 6-second intervals (MultiversX block time).
Detects arbitrage opportunities and triggers workflow execution automatically.
"""
import asyncio
from typing import Optional, Dict, Any, Callable
from datetime import datetime
from decimal import Decimal
import structlog

from src.services.xexchange_service import xexchange_service
from src.services.multi_dex_router import multi_dex_router
from src.services.market_monitor import market_monitor

logger = structlog.get_logger()


class RealtimeMonitor:
    """
    Real-time market monitoring service.

    Features:
    - 6-second interval monitoring (matches MultiversX block time)
    - Automatic arbitrage detection
    - Workflow trigger on opportunities
    - VC validity checking
    - Graceful shutdown
    """

    def __init__(self):
        self.is_running = False
        self.monitoring_task: Optional[asyncio.Task] = None
        self.workflow_callback: Optional[Callable] = None

        # Monitoring configuration
        self.interval_seconds = 6  # MultiversX block time
        self.min_arbitrage_profit = Decimal("0.5")  # 0.5% minimum profit

        # Statistics
        self.stats = {
            "iterations": 0,
            "opportunities_detected": 0,
            "workflows_triggered": 0,
            "errors": 0,
            "started_at": None,
            "last_check": None
        }

    async def start_monitoring(
        self,
        user_id: str,
        permission_id: str,
        permissions: Dict[str, Any],
        strategy: str,
        strategy_params: Dict[str, Any],
        workflow_callback: Callable
    ) -> None:
        """
        Start continuous monitoring.

        Args:
            user_id: User ID
            permission_id: Permission/VC ID
            permissions: Permission constraints
            strategy: Trading strategy
            strategy_params: Strategy parameters
            workflow_callback: Async function to call when opportunity detected
        """
        if self.is_running:
            logger.warning("Monitor already running", user_id=user_id)
            return

        self.workflow_callback = workflow_callback
        self.is_running = True
        self.stats["started_at"] = datetime.utcnow()

        logger.info(
            "Starting real-time monitoring",
            user_id=user_id,
            strategy=strategy,
            interval=self.interval_seconds
        )

        # Start monitoring task
        self.monitoring_task = asyncio.create_task(
            self._monitoring_loop(
                user_id=user_id,
                permission_id=permission_id,
                permissions=permissions,
                strategy=strategy,
                strategy_params=strategy_params
            )
        )

    async def stop_monitoring(self) -> Dict[str, Any]:
        """Stop continuous monitoring and return statistics."""
        if not self.is_running:
            logger.warning("Monitor not running")
            return self.stats

        logger.info("Stopping real-time monitoring")
        self.is_running = False

        # Cancel monitoring task
        if self.monitoring_task:
            self.monitoring_task.cancel()
            try:
                await self.monitoring_task
            except asyncio.CancelledError:
                pass

        return self.stats

    async def _monitoring_loop(
        self,
        user_id: str,
        permission_id: str,
        permissions: Dict[str, Any],
        strategy: str,
        strategy_params: Dict[str, Any]
    ) -> None:
        """Main monitoring loop."""
        try:
            while self.is_running:
                iteration_start = asyncio.get_event_loop().time()

                try:
                    # Check VC validity
                    is_valid = await self._check_vc_validity(permission_id, permissions)

                    if not is_valid:
                        logger.warning(
                            "VC no longer valid, stopping monitor",
                            permission_id=permission_id
                        )
                        self.is_running = False
                        break

                    # Check market conditions
                    opportunity = await self._check_market_opportunity(
                        strategy,
                        strategy_params,
                        permissions
                    )

                    if opportunity:
                        self.stats["opportunities_detected"] += 1

                        logger.info(
                            "Opportunity detected, triggering workflow",
                            type=opportunity["type"],
                            profit=opportunity.get("profit_percent")
                        )

                        # Trigger workflow
                        if self.workflow_callback:
                            try:
                                await self.workflow_callback(
                                    user_id=user_id,
                                    permission_id=permission_id,
                                    permissions=permissions,
                                    strategy=strategy,
                                    strategy_params=strategy_params,
                                    triggered_by=opportunity
                                )
                                self.stats["workflows_triggered"] += 1
                            except Exception as e:
                                logger.error(
                                    "Workflow execution failed",
                                    error=str(e)
                                )
                                self.stats["errors"] += 1

                    # Update stats
                    self.stats["iterations"] += 1
                    self.stats["last_check"] = datetime.utcnow().isoformat()

                except Exception as e:
                    logger.error("Monitoring iteration failed", error=str(e))
                    self.stats["errors"] += 1

                # Sleep for remaining time to maintain 6-second interval
                iteration_time = asyncio.get_event_loop().time() - iteration_start
                sleep_time = max(0, self.interval_seconds - iteration_time)

                if sleep_time > 0:
                    await asyncio.sleep(sleep_time)

        except asyncio.CancelledError:
            logger.info("Monitoring loop cancelled")
        except Exception as e:
            logger.error("Monitoring loop failed", error=str(e))
            self.stats["errors"] += 1
        finally:
            self.is_running = False

    async def _check_vc_validity(
        self,
        permission_id: str,
        permissions: Dict[str, Any]
    ) -> bool:
        """
        Check if VC/permission is still valid.

        Checks:
        - Not expired
        - Not revoked
        - Daily volume limits not exceeded
        """
        try:
            # Check expiration
            expires_at = permissions.get("expires_at")
            if expires_at:
                if isinstance(expires_at, str):
                    from dateutil import parser
                    expires_at = parser.parse(expires_at)

                if datetime.utcnow() > expires_at.replace(tzinfo=None):
                    logger.warning("Permission expired", permission_id=permission_id)
                    return False

            # Check revocation status
            if permissions.get("revoked", False):
                logger.warning("Permission revoked", permission_id=permission_id)
                return False

            # Check daily volume limit
            daily_volume_used = Decimal(str(permissions.get("daily_volume_used", 0)))
            max_daily_volume = Decimal(str(permissions.get("max_daily_volume", float("inf"))))

            if daily_volume_used >= max_daily_volume:
                logger.warning(
                    "Daily volume limit exceeded",
                    permission_id=permission_id,
                    used=float(daily_volume_used),
                    max=float(max_daily_volume)
                )
                return False

            return True

        except Exception as e:
            logger.error("VC validity check failed", error=str(e))
            return False

    async def _check_market_opportunity(
        self,
        strategy: str,
        strategy_params: Dict[str, Any],
        permissions: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Check for trading opportunities based on strategy.

        Returns:
            Opportunity dict if found, None otherwise
        """
        try:
            if strategy == "arbitrage":
                return await self._check_arbitrage_opportunity(
                    strategy_params,
                    permissions
                )
            elif strategy == "dca":
                return await self._check_dca_opportunity(strategy_params)
            elif strategy == "yield_optimizer":
                return await self._check_yield_opportunity(
                    strategy_params,
                    permissions
                )
            elif strategy == "grid":
                return await self._check_grid_opportunity(strategy_params)

            return None

        except Exception as e:
            logger.error("Market opportunity check failed", error=str(e))
            return None

    async def _check_arbitrage_opportunity(
        self,
        params: Dict[str, Any],
        permissions: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Check for arbitrage opportunities."""
        try:
            tokens = params.get("tokens", ["EGLD-000000", "MEX-455c57"])
            min_profit = Decimal(str(params.get("min_profit_percent", self.min_arbitrage_profit)))

            for token in tokens:
                # Check single-DEX arbitrage
                xex_opportunities = await xexchange_service.find_arbitrage_opportunities(
                    token,
                    min_profit
                )

                if xex_opportunities:
                    best_opp = max(xex_opportunities, key=lambda x: x["profit_percent"])

                    # Verify profit meets threshold
                    if Decimal(str(best_opp["profit_percent"])) >= min_profit:
                        return {
                            "type": "arbitrage",
                            "token": token,
                            "profit_percent": best_opp["profit_percent"],
                            "opportunity": best_opp,
                            "detected_at": datetime.utcnow().isoformat()
                        }

                # Check cross-DEX arbitrage
                cross_dex_opps = await multi_dex_router.find_cross_dex_arbitrage(
                    token,
                    min_profit
                )

                if cross_dex_opps:
                    best_opp = max(cross_dex_opps, key=lambda x: x["profit_percent"])

                    if Decimal(str(best_opp["profit_percent"])) >= min_profit:
                        return {
                            "type": "cross_dex_arbitrage",
                            "token": token,
                            "profit_percent": best_opp["profit_percent"],
                            "opportunity": best_opp,
                            "detected_at": datetime.utcnow().isoformat()
                        }

            return None

        except Exception as e:
            logger.error("Arbitrage check failed", error=str(e))
            return None

    async def _check_dca_opportunity(
        self,
        params: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Check if DCA interval has been reached."""
        try:
            # Check if enough time has passed since last DCA
            interval_hours = params.get("interval_hours", 24)
            last_execution = params.get("last_execution")

            if last_execution:
                from dateutil import parser
                last_exec_time = parser.parse(last_execution)
                hours_since = (datetime.utcnow() - last_exec_time.replace(tzinfo=None)).total_seconds() / 3600

                if hours_since < interval_hours:
                    return None  # Not time yet

            # DCA opportunity detected
            return {
                "type": "dca",
                "reason": "DCA interval reached",
                "detected_at": datetime.utcnow().isoformat()
            }

        except Exception as e:
            logger.error("DCA check failed", error=str(e))
            return None

    async def _check_yield_opportunity(
        self,
        params: Dict[str, Any],
        permissions: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Check for better yield opportunities."""
        try:
            min_apy = Decimal(str(params.get("min_apy", 15)))

            # Get current best pools
            market_pulse = await market_monitor.get_market_pulse()
            best_pools = market_pulse.get("top_pools", [])

            for pool in best_pools:
                pool_apy = Decimal(str(pool.get("apy", 0)))

                if pool_apy >= min_apy:
                    return {
                        "type": "yield_optimization",
                        "pool": pool,
                        "apy": float(pool_apy),
                        "detected_at": datetime.utcnow().isoformat()
                    }

            return None

        except Exception as e:
            logger.error("Yield check failed", error=str(e))
            return None

    async def _check_grid_opportunity(
        self,
        params: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Check if grid trading conditions are met."""
        try:
            # Grid trading is typically set up once, not continuously triggered
            # But we can check if market conditions have changed
            token = params.get("token", "EGLD-000000")
            quote = params.get("quote_token", "USDC-c76f1f")

            pair_data = await xexchange_service.get_pair_data(token, quote)

            if pair_data:
                current_price = Decimal(str(pair_data.get("firstTokenPriceUSD", 0)))
                target_price = params.get("target_price")

                if target_price:
                    price_diff = abs((current_price - Decimal(str(target_price))) / current_price)

                    # Trigger if price moved more than 2%
                    if price_diff > Decimal("0.02"):
                        return {
                            "type": "grid_rebalance",
                            "current_price": float(current_price),
                            "target_price": target_price,
                            "detected_at": datetime.utcnow().isoformat()
                        }

            return None

        except Exception as e:
            logger.error("Grid check failed", error=str(e))
            return None

    def get_stats(self) -> Dict[str, Any]:
        """Get monitoring statistics."""
        stats = self.stats.copy()

        if stats["started_at"]:
            uptime = (datetime.utcnow() - stats["started_at"]).total_seconds()
            stats["uptime_seconds"] = uptime
            stats["uptime_formatted"] = self._format_uptime(uptime)

        return stats

    def _format_uptime(self, seconds: float) -> str:
        """Format uptime in human-readable format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)

        return f"{hours}h {minutes}m {secs}s"


# Global service instance
realtime_monitor = RealtimeMonitor()
