"""Price broadcasting service for WebSocket clients."""
import asyncio
from typing import Dict, Set
from datetime import datetime
import structlog

from src.services.websocket_manager import connection_manager
from src.services.price_collector_dual import dual_collector

logger = structlog.get_logger()


class PriceBroadcaster:
    """Broadcasts price updates to WebSocket clients in real-time."""

    def __init__(self):
        self.is_running = False
        self.broadcast_task = None
        self.last_prices: Dict[str, float] = {}
        self.tracked_tokens: Set[str] = {
            "EGLD-000000",
            "MEX-455c57",
            "USDC-c76f1f",
            "WEGLD-bd4d79",
            "RIDE-7d18e9",
            "UTK-2f80e9"
        }

    async def start(self):
        """Start broadcasting price updates."""
        if self.is_running:
            logger.warning("price_broadcaster_already_running")
            return

        self.is_running = True
        self.broadcast_task = asyncio.create_task(self._broadcast_loop())
        logger.info("price_broadcaster_started")

    async def stop(self):
        """Stop broadcasting price updates."""
        self.is_running = False

        if self.broadcast_task:
            self.broadcast_task.cancel()
            try:
                await self.broadcast_task
            except asyncio.CancelledError:
                pass

        logger.info("price_broadcaster_stopped")

    async def _broadcast_loop(self):
        """Main broadcasting loop - checks for price changes and broadcasts."""
        while self.is_running:
            try:
                # Get current prices from memory collector
                current_prices = await self._get_current_prices()

                # Check for price changes and broadcast
                for token_id, current_price in current_prices.items():
                    last_price = self.last_prices.get(token_id)

                    # Broadcast if price changed or first time
                    if last_price is None or abs(current_price - last_price) > 0.0001:
                        # Calculate change percentage
                        change_percent = 0.0
                        if last_price and last_price > 0:
                            change_percent = ((current_price - last_price) / last_price) * 100

                        # Broadcast to WebSocket clients
                        await connection_manager.broadcast_price_update(
                            token_id=token_id,
                            price=current_price,
                            metadata={
                                "change_percent": round(change_percent, 4),
                                "previous_price": last_price,
                                "source": "real-time"
                            }
                        )

                        self.last_prices[token_id] = current_price

                # Wait before next check (10 seconds for real-time feel)
                await asyncio.sleep(10)

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("price_broadcast_error", error=str(e))
                await asyncio.sleep(10)

    async def _get_current_prices(self) -> Dict[str, float]:
        """Get current prices from the price collector."""
        prices = {}

        try:
            # Get prices directly from memory collector's price_history
            for token_id in self.tracked_tokens:
                try:
                    # Access the in-memory price history directly
                    if token_id in dual_collector.memory_collector.price_history:
                        history = dual_collector.memory_collector.price_history[token_id]
                        if history and len(history) > 0:
                            # Get the latest price (last item in list)
                            latest_timestamp, latest_price = history[-1]
                            prices[token_id] = latest_price
                            logger.debug("got_price", token=token_id, price=latest_price)

                except Exception as e:
                    logger.debug("failed_to_get_price", token=token_id, error=str(e))

        except Exception as e:
            logger.error("failed_to_get_prices", error=str(e))

        logger.info("fetched_current_prices", count=len(prices), tokens=list(prices.keys()))
        return prices

    async def broadcast_price_now(self, token_id: str, price: float):
        """Immediately broadcast a price update (for manual triggers)."""
        last_price = self.last_prices.get(token_id)
        change_percent = 0.0

        if last_price and last_price > 0:
            change_percent = ((price - last_price) / last_price) * 100

        await connection_manager.broadcast_price_update(
            token_id=token_id,
            price=price,
            metadata={
                "change_percent": round(change_percent, 4),
                "previous_price": last_price,
                "source": "manual"
            }
        )

        self.last_prices[token_id] = price


# Global broadcaster instance
price_broadcaster = PriceBroadcaster()
