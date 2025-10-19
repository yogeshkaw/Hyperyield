"""Hybrid price storage - combines in-memory and database persistence."""
import asyncio
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Dict, Optional
import structlog
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from src.services.xexchange_service import xexchange_service
from src.services.price_collector_memory import memory_price_collector
from src.models.price_history import TokenPriceHistory, PairPriceHistory
from src.services.database import get_db

logger = structlog.get_logger()


class HybridPriceStorage:
    """
    Hybrid storage combining in-memory and database persistence.

    Strategy:
    - Recent data (< 24h): In-memory for speed
    - Historical data (> 24h): PostgreSQL for persistence
    - Archive every hour: Move old memory data to database
    """

    def __init__(self):
        self.archival_interval = 3600  # Archive every hour
        self.memory_retention_hours = 24  # Keep 24h in memory
        self.is_archiving = False

    async def get_price_history(
        self,
        token_id: str,
        start_time: datetime,
        end_time: datetime,
        interval_minutes: int = 60,
        db: Optional[AsyncSession] = None
    ) -> List[Dict]:
        """
        Get price history from best available source.

        Logic:
        1. If requested range is < 24h ago: Use memory (fastest)
        2. If requested range is > 24h ago: Use database
        3. If range spans both: Combine both sources

        Args:
            token_id: Token identifier
            start_time: Start of time range
            end_time: End of time range
            interval_minutes: Desired interval
            db: Database session (optional)

        Returns:
            Combined price history from memory and/or database
        """
        try:
            now = datetime.utcnow()
            memory_cutoff = now - timedelta(hours=self.memory_retention_hours)

            memory_data = []
            db_data = []

            # Determine which sources to use
            use_memory = end_time > memory_cutoff
            use_database = start_time < memory_cutoff

            # Get from memory if needed
            if use_memory:
                memory_start = max(start_time, memory_cutoff)
                memory_data = await memory_price_collector.get_historical_prices(
                    token_id=token_id,
                    start_time=memory_start,
                    end_time=end_time,
                    interval_minutes=interval_minutes
                )

                logger.info(
                    "Retrieved from memory",
                    token=token_id,
                    points=len(memory_data),
                    start=memory_start.isoformat()
                )

            # Get from database if needed
            if use_database and db:
                db_end = min(end_time, memory_cutoff)
                db_data = await self._get_from_database(
                    token_id=token_id,
                    start_time=start_time,
                    end_time=db_end,
                    interval_minutes=interval_minutes,
                    db=db
                )

                logger.info(
                    "Retrieved from database",
                    token=token_id,
                    points=len(db_data),
                    end=db_end.isoformat()
                )

            # Combine and sort by timestamp
            combined = db_data + memory_data
            combined.sort(key=lambda x: x["timestamp"])

            logger.info(
                "Hybrid query complete",
                token=token_id,
                total_points=len(combined),
                from_db=len(db_data),
                from_memory=len(memory_data)
            )

            return combined

        except Exception as e:
            logger.error("Hybrid query failed", error=str(e))
            # Fallback to memory only
            return await memory_price_collector.get_historical_prices(
                token_id=token_id,
                start_time=start_time,
                end_time=end_time,
                interval_minutes=interval_minutes
            )

    async def _get_from_database(
        self,
        token_id: str,
        start_time: datetime,
        end_time: datetime,
        interval_minutes: int,
        db: AsyncSession
    ) -> List[Dict]:
        """Retrieve historical data from PostgreSQL."""
        try:
            # Query database
            stmt = select(TokenPriceHistory).where(
                and_(
                    TokenPriceHistory.token_id == token_id,
                    TokenPriceHistory.timestamp >= start_time,
                    TokenPriceHistory.timestamp <= end_time
                )
            ).order_by(TokenPriceHistory.timestamp)

            result = await db.execute(stmt)
            rows = result.scalars().all()

            if not rows:
                return []

            # Convert to API format with resampling if needed
            data = []
            for row in rows:
                data.append({
                    "timestamp": row.timestamp.isoformat(),
                    "price": float(row.price_usd),
                    "volume": float(row.volume_24h) if row.volume_24h else 0,
                    "source": "database"
                })

            # Apply resampling if interval doesn't match
            # (For now, return as-is. Can add OHLC aggregation later)

            return data

        except Exception as e:
            logger.error("Database query failed", error=str(e))
            return []

    async def archive_old_data(self, db: AsyncSession):
        """
        Archive old memory data to database.

        Moves data older than 24 hours from memory to PostgreSQL.
        This runs periodically to ensure long-term persistence.
        """
        try:
            logger.info("Starting data archival")

            cutoff_time = datetime.utcnow() - timedelta(hours=self.memory_retention_hours)
            archived_count = 0

            # Archive each token's data
            for token_id, price_history in memory_price_collector.price_history.items():
                # Find old data points
                old_data = [(ts, price) for ts, price in price_history if ts < cutoff_time]

                if not old_data:
                    continue

                # Save to database
                for timestamp, price in old_data:
                    try:
                        # Check if already exists
                        stmt = select(TokenPriceHistory).where(
                            and_(
                                TokenPriceHistory.token_id == token_id,
                                TokenPriceHistory.timestamp == timestamp
                            )
                        )
                        result = await db.execute(stmt)
                        existing = result.scalar_one_or_none()

                        if not existing:
                            # Create new record
                            record = TokenPriceHistory(
                                token_id=token_id,
                                price_usd=Decimal(str(price)),
                                volume_24h=None,  # Not available in memory
                                timestamp=timestamp,
                                source="xExchange"
                            )
                            db.add(record)
                            archived_count += 1

                    except Exception as e:
                        logger.warning("Failed to archive data point", error=str(e))
                        continue

                # Remove archived data from memory
                memory_price_collector.price_history[token_id] = [
                    (ts, price) for ts, price in price_history
                    if ts >= cutoff_time
                ]

            # Commit all changes
            await db.commit()

            logger.info(
                "Archival complete",
                archived=archived_count,
                cutoff=cutoff_time.isoformat()
            )

            return archived_count

        except Exception as e:
            logger.error("Archival failed", error=str(e))
            await db.rollback()
            return 0

    async def run_archival_loop(self):
        """Background task that periodically archives data."""
        self.is_archiving = True
        logger.info(
            "Starting archival loop",
            interval=self.archival_interval,
            retention_hours=self.memory_retention_hours
        )

        while self.is_archiving:
            try:
                # Get database session
                async for db in get_db():
                    await self.archive_old_data(db)
                    break  # Exit after one iteration

                # Wait before next archival
                await asyncio.sleep(self.archival_interval)

            except Exception as e:
                logger.error("Archival loop error", error=str(e))
                await asyncio.sleep(60)  # Short delay before retry

    async def start(self):
        """Start the hybrid storage system."""
        logger.info("Starting hybrid price storage")

        # Start archival background task
        asyncio.create_task(self.run_archival_loop())

        logger.info("Hybrid storage started - archiving every hour")

    async def stop(self):
        """Stop the hybrid storage system."""
        self.is_archiving = False
        logger.info("Hybrid storage stopped")

    def get_stats(self) -> Dict:
        """Get statistics about hybrid storage."""
        memory_stats = memory_price_collector.get_stats()

        return {
            "memory": memory_stats,
            "archival": {
                "is_running": self.is_archiving,
                "interval_seconds": self.archival_interval,
                "retention_hours": self.memory_retention_hours
            },
            "strategy": "hybrid (memory + database)"
        }


# Global instance
hybrid_storage = HybridPriceStorage()
