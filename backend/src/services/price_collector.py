"""Background service to collect and store token prices."""
import asyncio
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List
import structlog

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from src.config.settings import settings
from src.models.price_history import TokenPriceHistory, PairPriceHistory, Base
from src.services.xexchange_service import xexchange_service

logger = structlog.get_logger()


class PriceCollector:
    """
    Collects token prices periodically and stores them in database.

    This enables real historical data for charts instead of mock data.
    """

    def __init__(self):
        # Create async database engine
        self.engine = create_async_engine(
            settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'),
            echo=False,
            pool_size=5,
            max_overflow=10
        )
        self.async_session = async_sessionmaker(
            self.engine,
            class_=AsyncSession,
            expire_on_commit=False
        )

        # Tokens to track (can be configured)
        self.tracked_tokens = [
            "EGLD-000000",
            "WEGLD-bd4d79",
            "MEX-455c57",
            "USDC-c76f1f",
            "RIDE-7d18e9",
            "UTK-2f80e9",
        ]

        self.collection_interval = 60  # Collect every 60 seconds (1 minute)
        self.is_running = False

    async def initialize_database(self):
        """Create database tables if they don't exist."""
        try:
            async with self.engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("Price history database tables initialized")
        except Exception as e:
            logger.error("Failed to initialize database", error=str(e))
            raise

    async def collect_token_price(self, session: AsyncSession, token_id: str):
        """Collect and store a single token price."""
        try:
            # Get current price from xExchange
            price = await xexchange_service.get_token_price(token_id)

            if price and price > 0:
                # Create price history record
                price_record = TokenPriceHistory(
                    token_id=token_id,
                    price_usd=price,
                    timestamp=datetime.utcnow(),
                    source="xExchange"
                )

                session.add(price_record)

                logger.info(
                    "Collected price",
                    token=token_id,
                    price=float(price)
                )
                return True
            else:
                logger.warning("Invalid price received", token=token_id, price=price)
                return False

        except Exception as e:
            logger.error("Failed to collect price", token=token_id, error=str(e))
            return False

    async def collect_all_prices(self):
        """Collect prices for all tracked tokens."""
        async with self.async_session() as session:
            try:
                success_count = 0

                for token_id in self.tracked_tokens:
                    if await self.collect_token_price(session, token_id):
                        success_count += 1

                    # Small delay between requests to avoid rate limiting
                    await asyncio.sleep(0.5)

                # Commit all collected prices
                await session.commit()

                logger.info(
                    "Price collection cycle complete",
                    successful=success_count,
                    total=len(self.tracked_tokens)
                )

            except Exception as e:
                await session.rollback()
                logger.error("Price collection failed", error=str(e))

    async def get_historical_prices(
        self,
        token_id: str,
        start_time: datetime,
        end_time: datetime,
        interval_minutes: int = 60
    ) -> List[dict]:
        """
        Get historical prices from database with resampling.

        Args:
            token_id: Token identifier
            start_time: Start of time range
            end_time: End of time range
            interval_minutes: Desired interval in minutes (1, 5, 15, 60, 240, 1440)

        Returns:
            List of price history dictionaries
        """
        async with self.async_session() as session:
            try:
                # Query price history
                stmt = select(TokenPriceHistory).where(
                    TokenPriceHistory.token_id == token_id,
                    TokenPriceHistory.timestamp >= start_time,
                    TokenPriceHistory.timestamp <= end_time
                ).order_by(TokenPriceHistory.timestamp)

                result = await session.execute(stmt)
                records = result.scalars().all()

                if not records:
                    logger.warning(
                        "No historical data found",
                        token=token_id,
                        start=start_time,
                        end=end_time
                    )
                    return []

                # Resample data to requested interval
                resampled = self._resample_prices(records, interval_minutes)

                logger.info(
                    "Retrieved historical prices",
                    token=token_id,
                    records=len(records),
                    resampled=len(resampled)
                )

                return resampled

            except Exception as e:
                logger.error("Failed to get historical prices", error=str(e))
                return []

    def _resample_prices(
        self,
        records: List[TokenPriceHistory],
        interval_minutes: int
    ) -> List[dict]:
        """
        Resample price records to desired interval using OHLC logic.

        Groups records into buckets and calculates open/high/low/close.
        """
        if not records:
            return []

        resampled = []
        current_bucket = []
        bucket_start = records[0].timestamp.replace(second=0, microsecond=0)
        bucket_interval = timedelta(minutes=interval_minutes)

        for record in records:
            # Check if record belongs to current bucket
            while record.timestamp >= bucket_start + bucket_interval:
                # Finalize current bucket if it has data
                if current_bucket:
                    resampled.append(self._create_ohlc_from_bucket(current_bucket, bucket_start))

                # Move to next bucket
                bucket_start += bucket_interval
                current_bucket = []

            # Add record to current bucket
            current_bucket.append(record)

        # Finalize last bucket
        if current_bucket:
            resampled.append(self._create_ohlc_from_bucket(current_bucket, bucket_start))

        return resampled

    def _create_ohlc_from_bucket(
        self,
        bucket: List[TokenPriceHistory],
        timestamp: datetime
    ) -> dict:
        """Create OHLC (Open-High-Low-Close) candle from bucket of records."""
        prices = [float(r.price_usd) for r in bucket]

        return {
            "timestamp": timestamp.isoformat(),
            "price": prices[-1],  # Close price
            "open": prices[0],
            "high": max(prices),
            "low": min(prices),
            "close": prices[-1],
            "volume": sum(float(r.volume_24h or 0) for r in bucket) / len(bucket)
        }

    async def run_collection_loop(self):
        """Main collection loop that runs continuously."""
        self.is_running = True
        logger.info(
            "Starting price collection loop",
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
        await self.initialize_database()
        asyncio.create_task(self.run_collection_loop())
        logger.info("Price collector started")

    async def stop(self):
        """Stop the price collector."""
        self.is_running = False
        await self.engine.dispose()
        logger.info("Price collector stopped")


# Global instance
price_collector = PriceCollector()
