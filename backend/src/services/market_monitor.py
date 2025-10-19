"""Real-time Market Monitor Service."""
import asyncio
from typing import Dict, List, Callable, Optional
from datetime import datetime
from decimal import Decimal
import structlog

from src.services.xexchange_service import xexchange_service
from src.services.cache import cache_manager

logger = structlog.get_logger()


class MarketMonitor:
    """
    Real-time market monitoring service.

    Features:
    - Price feed monitoring with configurable intervals
    - Price change alerts
    - Arbitrage opportunity detection
    - Market volatility tracking
    """

    def __init__(self):
        self.monitoring_tasks: Dict[str, asyncio.Task] = {}
        self.price_callbacks: Dict[str, List[Callable]] = {}
        self.alert_thresholds: Dict[str, Decimal] = {}
        self.running = False

    async def start(self):
        """Start market monitoring service."""
        self.running = True
        logger.info("Market monitor started")

    async def stop(self):
        """Stop market monitoring service."""
        self.running = False

        # Cancel all monitoring tasks
        for task in self.monitoring_tasks.values():
            task.cancel()

        self.monitoring_tasks.clear()
        logger.info("Market monitor stopped")

    async def monitor_token_price(
        self,
        token_id: str,
        interval_seconds: int = 10,
        alert_threshold_percent: Decimal = Decimal("5.0")
    ):
        """
        Monitor token price with alerts.

        Args:
            token_id: Token to monitor
            interval_seconds: Check interval in seconds
            alert_threshold_percent: Alert if price changes by this %
        """
        if token_id in self.monitoring_tasks:
            logger.warning("Token already being monitored", token=token_id)
            return

        self.alert_thresholds[token_id] = alert_threshold_percent

        async def monitor_loop():
            last_price = None

            while self.running:
                try:
                    current_price = await xexchange_service.get_token_price(token_id)

                    if current_price and last_price:
                        # Calculate price change
                        price_change = abs(current_price - last_price) / last_price * 100

                        if price_change >= alert_threshold_percent:
                            await self._trigger_price_alert(
                                token_id,
                                last_price,
                                current_price,
                                price_change
                            )

                    last_price = current_price

                    # Store in cache for quick access
                    if current_price:
                        await cache_manager.set(
                            f"monitor:price:{token_id}",
                            str(current_price),
                            ttl=interval_seconds * 2
                        )

                    await asyncio.sleep(interval_seconds)

                except asyncio.CancelledError:
                    break
                except Exception as e:
                    logger.error("Price monitoring error", token=token_id, error=str(e))
                    await asyncio.sleep(interval_seconds)

        task = asyncio.create_task(monitor_loop())
        self.monitoring_tasks[token_id] = task

        logger.info("Token price monitoring started",
                   token=token_id,
                   interval=interval_seconds,
                   threshold=float(alert_threshold_percent))

    async def monitor_arbitrage_opportunities(
        self,
        tokens: List[str],
        interval_seconds: int = 30,
        min_profit_percent: Decimal = Decimal("1.0")
    ):
        """
        Monitor for arbitrage opportunities across pairs.

        Args:
            tokens: List of tokens to monitor
            interval_seconds: Check interval
            min_profit_percent: Minimum profit % to alert
        """
        async def arbitrage_loop():
            while self.running:
                try:
                    for token in tokens:
                        opportunities = await xexchange_service.find_arbitrage_opportunities(
                            token,
                            min_profit_percent
                        )

                        if opportunities:
                            await self._trigger_arbitrage_alert(token, opportunities)

                            # Cache opportunities
                            import json
                            await cache_manager.set(
                                f"arbitrage:{token}",
                                json.dumps(opportunities),
                                ttl=interval_seconds * 2
                            )

                    await asyncio.sleep(interval_seconds)

                except asyncio.CancelledError:
                    break
                except Exception as e:
                    logger.error("Arbitrage monitoring error", error=str(e))
                    await asyncio.sleep(interval_seconds)

        task = asyncio.create_task(arbitrage_loop())
        self.monitoring_tasks["arbitrage"] = task

        logger.info("Arbitrage monitoring started",
                   tokens=tokens,
                   interval=interval_seconds,
                   min_profit=float(min_profit_percent))

    async def get_market_pulse(self) -> Dict:
        """
        Get current market pulse - overall market health indicators.

        Returns:
            Market health metrics
        """
        try:
            overview = await xexchange_service.get_market_overview()

            # Calculate volatility index from recent price changes
            # This is simplified - in production, use actual volatility calculation
            volatility = await self._calculate_market_volatility()

            pulse = {
                **overview,
                "volatility_index": volatility,
                "market_sentiment": self._determine_sentiment(volatility),
                "timestamp": datetime.utcnow().isoformat()
            }

            logger.info("Market pulse retrieved", volatility=volatility)
            return pulse

        except Exception as e:
            logger.error("Get market pulse failed", error=str(e))
            return {
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }

    async def _calculate_market_volatility(self) -> float:
        """Calculate market volatility index."""
        # Simplified volatility calculation
        # In production, calculate from actual price movements
        try:
            # Get top pairs
            pairs = await xexchange_service.get_all_pairs(limit=20)

            if not pairs:
                return 0.0

            # Calculate average volatility from volume/TVL ratio
            volatilities = []
            for pair in pairs:
                tvl = Decimal(str(pair.get("totalValueLockedUSD", 1)))
                volume = Decimal(str(pair.get("volumeUSD24h", 0)))

                if tvl > 0:
                    vol_ratio = (volume / tvl) * 100
                    volatilities.append(float(vol_ratio))

            if volatilities:
                avg_volatility = sum(volatilities) / len(volatilities)
                return round(avg_volatility, 2)

            return 0.0

        except Exception as e:
            logger.error("Calculate volatility failed", error=str(e))
            return 0.0

    def _determine_sentiment(self, volatility: float) -> str:
        """Determine market sentiment from volatility."""
        if volatility < 5:
            return "stable"
        elif volatility < 15:
            return "moderate"
        elif volatility < 30:
            return "volatile"
        else:
            return "highly_volatile"

    async def _trigger_price_alert(
        self,
        token_id: str,
        old_price: Decimal,
        new_price: Decimal,
        change_percent: Decimal
    ):
        """Trigger price change alert."""
        direction = "up" if new_price > old_price else "down"

        alert = {
            "type": "price_alert",
            "token": token_id,
            "old_price": float(old_price),
            "new_price": float(new_price),
            "change_percent": float(change_percent),
            "direction": direction,
            "timestamp": datetime.utcnow().isoformat()
        }

        logger.warning("Price alert triggered",
                      token=token_id,
                      change=float(change_percent),
                      direction=direction)

        # Store alert
        await cache_manager.set(
            f"alert:price:{token_id}:{int(datetime.utcnow().timestamp())}",
            str(alert),
            ttl=3600  # Keep alerts for 1 hour
        )

        # Execute callbacks
        if token_id in self.price_callbacks:
            for callback in self.price_callbacks[token_id]:
                try:
                    await callback(alert)
                except Exception as e:
                    logger.error("Price callback failed", error=str(e))

    async def _trigger_arbitrage_alert(self, token: str, opportunities: List[Dict]):
        """Trigger arbitrage opportunity alert."""
        alert = {
            "type": "arbitrage_alert",
            "token": token,
            "opportunities": opportunities,
            "best_profit": opportunities[0]["profit_percent"] if opportunities else 0,
            "timestamp": datetime.utcnow().isoformat()
        }

        logger.info("Arbitrage alert triggered",
                   token=token,
                   count=len(opportunities),
                   best_profit=alert["best_profit"])

        # Store alert
        await cache_manager.set(
            f"alert:arbitrage:{token}:{int(datetime.utcnow().timestamp())}",
            str(alert),
            ttl=3600
        )

    def register_price_callback(self, token_id: str, callback: Callable):
        """Register callback for price alerts."""
        if token_id not in self.price_callbacks:
            self.price_callbacks[token_id] = []

        self.price_callbacks[token_id].append(callback)
        logger.info("Price callback registered", token=token_id)

    async def get_monitored_tokens(self) -> List[str]:
        """Get list of currently monitored tokens."""
        return [
            token for token, task in self.monitoring_tasks.items()
            if not task.done() and token != "arbitrage"
        ]

    async def stop_monitoring_token(self, token_id: str):
        """Stop monitoring a specific token."""
        if token_id in self.monitoring_tasks:
            self.monitoring_tasks[token_id].cancel()
            del self.monitoring_tasks[token_id]
            logger.info("Stopped monitoring token", token=token_id)


# Global service instance
market_monitor = MarketMonitor()
