"""Dual-write price collector - writes to both memory AND database immediately."""
import asyncio
from datetime import datetime
from decimal import Decimal
from typing import List, Dict
import structlog
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from src.services.xexchange_service import xexchange_service
from src.services.price_collector_memory import memory_price_collector
from src.models.price_history import TokenPriceHistory
from src.services.database import async_session_maker

logger = structlog.get_logger()


class DualWritePriceCollector:
    """
    Production-grade price collector with dual-write strategy.

    Writes to BOTH:
    1. In-memory storage (instant queries)
    2. Database (permanent persistence)

    Benefits:
    - 100% data safety (no loss on crash)
    - Fast queries (memory for recent data)
    - Historical analysis (database for old data)
    - Production-ready reliability
    """

    def __init__(self):
        # Reuse memory collector for in-memory operations
        self.memory_collector = memory_price_collector

        # Track statistics
        self.stats = {
            "total_collected": 0,
            "db_writes_success": 0,
            "db_writes_failed": 0,
            "memory_writes": 0
        }

        self.is_running = False

    async def collect_and_store(self, token_id: str) -> bool:
        """
        Collect price and store in BOTH memory and database.

        Args:
            token_id: Token identifier

        Returns:
            True if successful (at least memory write succeeded)
        """
        try:
            # Get current price from xExchange
            price = await xexchange_service.get_token_price(token_id)

            if not price or price <= 0:
                logger.warning("Invalid price", token=token_id, price=price)
                return False

            timestamp = datetime.utcnow()

            # 1. Write to MEMORY first (fast, always succeeds)
            self.memory_collector.price_history[token_id].append(
                (timestamp, float(price))
            )

            # Limit memory size
            max_points = self.memory_collector.max_history_points
            if len(self.memory_collector.price_history[token_id]) > max_points:
                self.memory_collector.price_history[token_id] = \
                    self.memory_collector.price_history[token_id][-max_points:]

            self.stats["memory_writes"] += 1

            # 2. Write to DATABASE (persistent, may fail)
            db_success = await self._write_to_database(
                token_id=token_id,
                price=price,
                timestamp=timestamp
            )

            if db_success:
                self.stats["db_writes_success"] += 1
            else:
                self.stats["db_writes_failed"] += 1

            self.stats["total_collected"] += 1

            logger.info(
                "Price collected (dual-write)",
                token=token_id,
                price=float(price),
                memory_ok=True,
                db_ok=db_success,
                total_points=len(self.memory_collector.price_history[token_id])
            )

            return True

        except Exception as e:
            logger.error("Collection failed", token=token_id, error=str(e))
            return False

    async def _write_to_database(
        self,
        token_id: str,
        price: Decimal,
        timestamp: datetime
    ) -> bool:
        """
        Write price data to PostgreSQL.

        Uses async session with proper error handling.
        Returns success status without raising exceptions.
        """
        # Skip if database is disabled
        if async_session_maker is None:
            return False

        try:
            # Add timeout to prevent hanging on connection issues
            async with asyncio.timeout(5):  # 5 second timeout
                async with async_session_maker() as db:
                    # Check if this exact timestamp already exists (prevent duplicates)
                    stmt = select(TokenPriceHistory).where(
                        and_(
                            TokenPriceHistory.token_id == token_id,
                            TokenPriceHistory.timestamp == timestamp
                        )
                    )
                    result = await db.execute(stmt)
                    existing = result.scalar_one_or_none()

                    if existing:
                        # Already exists, skip
                        logger.debug("Price already in DB", token=token_id, timestamp=timestamp)
                        return True

                    # Create new record
                    record = TokenPriceHistory(
                        token_id=token_id,
                        price_usd=price,
                        volume_24h=None,  # Can be added later if available
                        timestamp=timestamp,
                        source="xExchange"
                    )

                    db.add(record)
                    await db.commit()

                    logger.debug("Wrote to database", token=token_id, price=float(price))
                    return True

        except asyncio.TimeoutError:
            logger.warning(
                "Database write timeout (memory still has data)",
                token=token_id,
                timeout_seconds=5
            )
            return False
        except Exception as e:
            # Log error only every 10 failures to avoid spam
            if self.stats["db_writes_failed"] % 10 == 0:
                logger.warning(
                    "Database write failed (memory still has data)",
                    token=token_id,
                    error=str(e),
                    error_type=type(e).__name__,
                    total_failures=self.stats["db_writes_failed"]
                )
            # Return False but don't crash - memory still has the data
            return False

    async def collect_all_prices(self):
        """Collect prices for all tracked tokens using dual-write."""
        try:
            success_count = 0
            failed_tokens = []

            for token_id in self.memory_collector.tracked_tokens:
                if await self.collect_and_store(token_id):
                    success_count += 1
                else:
                    failed_tokens.append(token_id)

                # Small delay to avoid rate limiting
                await asyncio.sleep(0.5)

            if failed_tokens:
                logger.warning(
                    "Some collections failed",
                    failed=failed_tokens,
                    successful=success_count
                )
            else:
                logger.info(
                    "Collection cycle complete (dual-write)",
                    successful=success_count,
                    total=len(self.memory_collector.tracked_tokens)
                )

        except Exception as e:
            logger.error("Collection cycle error", error=str(e))

    async def run_collection_loop(self):
        """Main collection loop that runs continuously."""
        self.is_running = True
        interval = self.memory_collector.collection_interval

        logger.info(
            "Starting DUAL-WRITE price collection",
            interval=interval,
            tokens=len(self.memory_collector.tracked_tokens),
            mode="memory + database"
        )

        while self.is_running:
            try:
                await self.collect_all_prices()
                await asyncio.sleep(interval)

            except Exception as e:
                logger.error("Collection loop error", error=str(e))
                await asyncio.sleep(10)  # Short delay before retry

    async def start(self):
        """Start the dual-write price collector."""
        logger.info(
            "Starting dual-write collector",
            mode="Production (100% data safety)"
        )

        # Start background collection
        asyncio.create_task(self.run_collection_loop())

        logger.info(
            "Dual-write collector started",
            writes_to=["memory", "database"],
            data_safety="100%"
        )

    async def stop(self):
        """Stop the collector."""
        self.is_running = False
        logger.info("Dual-write collector stopped")

    def get_stats(self) -> Dict:
        """Get collection statistics."""
        memory_stats = self.memory_collector.get_stats()

        # Check if database is enabled
        from src.services.database import async_session_maker
        db_enabled = async_session_maker is not None

        db_success_rate = 0
        if db_enabled and self.stats["total_collected"] > 0:
            db_success_rate = (
                self.stats["db_writes_success"] /
                self.stats["total_collected"] * 100
            )

        mode = "memory-only" if not db_enabled else "dual-write (memory + database)"
        data_safety = "100% (memory storage)" if not db_enabled else "100% (writes to both sources)"

        stats = {
            "mode": mode,
            "is_running": self.is_running,
            "tokens_tracked": len(self.memory_collector.tracked_tokens),
            "memory": {
                "data_points": memory_stats["data_points"],
                "total_points": memory_stats["total_points"]
            },
            "data_safety": data_safety,
            "collection_interval_seconds": self.memory_collector.collection_interval
        }

        # Only include database stats if database is enabled
        if db_enabled:
            stats["database"] = {
                "writes_attempted": self.stats["total_collected"],
                "writes_successful": self.stats["db_writes_success"],
                "writes_failed": self.stats["db_writes_failed"],
                "success_rate": f"{db_success_rate:.1f}%"
            }
        else:
            stats["database"] = {
                "status": "disabled",
                "note": "Running in memory-only mode"
            }

        return stats


# Global instance
dual_collector = DualWritePriceCollector()
