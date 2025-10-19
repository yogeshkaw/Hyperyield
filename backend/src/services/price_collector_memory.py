"""In-memory price collector - works without database."""
import asyncio
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Dict
from collections import defaultdict
import structlog

from src.services.xexchange_service import xexchange_service

logger = structlog.get_logger()


class InMemoryPriceCollector:
    """
    Collects token prices and stores them in memory.

    Works immediately without requiring PostgreSQL setup.
    Provides real historical data for charts.
    """

    def __init__(self):
        # In-memory storage: {token_id: [(timestamp, price), ...]}
        self.price_history: Dict[str, List[tuple]] = defaultdict(list)

        # Tokens to track
        self.tracked_tokens = [
            "EGLD-000000",
            "WEGLD-bd4d79",
            "MEX-455c57",
            "USDC-c76f1f",
            "RIDE-7d18e9",
            "UTK-2f80e9",
        ]

        self.collection_interval = 60  # Collect every 60 seconds
        self.is_running = False
        self.max_history_points = 10000  # Keep last 10k points per token (~7 days at 1min)

    async def collect_token_price(self, token_id: str) -> bool:
        """Collect and store a single token price in memory."""
        try:
            # Get current price from xExchange
            price = await xexchange_service.get_token_price(token_id)

            if price and price > 0:
                # Store in memory
                timestamp = datetime.utcnow()
                self.price_history[token_id].append((timestamp, float(price)))

                # Limit history size
                if len(self.price_history[token_id]) > self.max_history_points:
                    self.price_history[token_id] = self.price_history[token_id][-self.max_history_points:]

                logger.info(
                    "Collected price",
                    token=token_id,
                    price=float(price),
                    total_points=len(self.price_history[token_id])
                )
                return True
            else:
                logger.warning("Invalid price", token=token_id, price=price)
                return False

        except Exception as e:
            logger.error("Failed to collect price", token=token_id, error=str(e))
            return False

    async def collect_all_prices(self):
        """Collect prices for all tracked tokens."""
        try:
            success_count = 0

            for token_id in self.tracked_tokens:
                if await self.collect_token_price(token_id):
                    success_count += 1

                # Small delay to avoid rate limiting
                await asyncio.sleep(0.5)

            logger.info(
                "Price collection cycle complete",
                successful=success_count,
                total=len(self.tracked_tokens)
            )

        except Exception as e:
            logger.error("Price collection failed", error=str(e))

    async def get_historical_prices(
        self,
        token_id: str,
        start_time: datetime,
        end_time: datetime,
        interval_minutes: int = 60
    ) -> List[dict]:
        """
        Get historical prices from memory with resampling.

        Args:
            token_id: Token identifier
            start_time: Start of time range
            end_time: End of time range
            interval_minutes: Desired interval in minutes

        Returns:
            List of price history dictionaries
        """
        try:
            history = self.price_history.get(token_id, [])

            if not history:
                logger.warning("No historical data in memory", token=token_id)
                return []

            # Filter by time range
            filtered = [
                (ts, price) for ts, price in history
                if start_time <= ts <= end_time
            ]

            if not filtered:
                logger.warning(
                    "No data in time range",
                    token=token_id,
                    start=start_time,
                    end=end_time,
                    total_points=len(history)
                )
                return []

            # Resample to requested interval
            resampled = self._resample_prices(filtered, interval_minutes)

            logger.info(
                "Retrieved historical prices from memory",
                token=token_id,
                raw_points=len(filtered),
                resampled_points=len(resampled)
            )

            return resampled

        except Exception as e:
            logger.error("Failed to get historical prices", error=str(e))
            return []

    def _resample_prices(
        self,
        data: List[tuple],
        interval_minutes: int
    ) -> List[dict]:
        """
        Resample price data to desired interval using OHLC logic.

        Args:
            data: List of (timestamp, price) tuples
            interval_minutes: Target interval in minutes

        Returns:
            List of OHLC candles
        """
        if not data:
            return []

        resampled = []
        current_bucket = []
        bucket_start = data[0][0].replace(second=0, microsecond=0)
        bucket_interval = timedelta(minutes=interval_minutes)

        for timestamp, price in data:
            # Check if we need to start a new bucket
            while timestamp >= bucket_start + bucket_interval:
                # Finalize current bucket
                if current_bucket:
                    resampled.append(self._create_ohlc(current_bucket, bucket_start))

                # Move to next bucket
                bucket_start += bucket_interval
                current_bucket = []

            # Add to current bucket
            current_bucket.append(price)

        # Finalize last bucket
        if current_bucket:
            resampled.append(self._create_ohlc(current_bucket, bucket_start))

        return resampled

    def _create_ohlc(self, prices: List[float], timestamp: datetime) -> dict:
        """Create OHLC candle from bucket of prices."""
        return {
            "timestamp": timestamp.isoformat(),
            "price": prices[-1],  # Close price (last)
            "open": prices[0],    # Open price (first)
            "high": max(prices),  # Highest price
            "low": min(prices),   # Lowest price
            "close": prices[-1],  # Close price
            "volume": 0,  # Volume not available yet
            "source": "real"  # Mark as real data
        }

    async def run_collection_loop(self):
        """Main collection loop that runs continuously."""
        self.is_running = True
        logger.info(
            "Starting in-memory price collection",
            interval=self.collection_interval,
            tokens=len(self.tracked_tokens)
        )

        while self.is_running:
            try:
                await self.collect_all_prices()
                await asyncio.sleep(self.collection_interval)
            except Exception as e:
                logger.error("Collection loop error", error=str(e))
                await asyncio.sleep(10)  # Short delay before retry

    async def start(self):
        """Start the price collector as a background task."""
        logger.info("Starting in-memory price collector (no database required)")
        asyncio.create_task(self.run_collection_loop())
        logger.info("Price collector started successfully")

    async def stop(self):
        """Stop the price collector."""
        self.is_running = False
        logger.info("Price collector stopped")

    def get_stats(self) -> dict:
        """Get collection statistics."""
        return {
            "tokens_tracked": len(self.tracked_tokens),
            "data_points": {
                token: len(prices)
                for token, prices in self.price_history.items()
            },
            "total_points": sum(len(prices) for prices in self.price_history.values()),
            "is_running": self.is_running
        }


# Global instance
memory_price_collector = InMemoryPriceCollector()
