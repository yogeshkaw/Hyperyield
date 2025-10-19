"""Redis caching service."""
import redis.asyncio as redis
import json
from typing import Optional, Any
import structlog

from src.config.settings import settings

logger = structlog.get_logger()


class CacheManager:
    """Redis cache manager."""

    def __init__(self):
        self.redis: Optional[redis.Redis] = None

    async def connect(self):
        """Connect to Redis."""
        try:
            self.redis = await redis.from_url(
                settings.redis_url,
                encoding="utf-8",
                decode_responses=True
            )
            await self.redis.ping()
            logger.info("Redis cache connected")
        except Exception as e:
            logger.error("Redis connection failed", error=str(e))
            raise

    async def disconnect(self):
        """Disconnect from Redis."""
        if self.redis:
            await self.redis.close()
            logger.info("Redis connection closed")

    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if self.redis is None:
            return None  # Cache disabled, return None silently

        try:
            value = await self.redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.warning("Cache get failed", key=key, error=str(e))
            return None

    async def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Set value in cache with optional TTL."""
        if self.redis is None:
            return  # Cache disabled, skip silently

        try:
            serialized = json.dumps(value)
            if ttl:
                await self.redis.setex(key, ttl, serialized)
            else:
                await self.redis.set(key, serialized)
        except Exception as e:
            logger.warning("Cache set failed", key=key, error=str(e))

    async def delete(self, key: str):
        """Delete key from cache."""
        if self.redis is None:
            return  # Cache disabled, skip silently

        try:
            await self.redis.delete(key)
        except Exception as e:
            logger.warning("Cache delete failed", key=key, error=str(e))

    async def exists(self, key: str) -> bool:
        """Check if key exists."""
        if self.redis is None:
            return False  # Cache disabled, return False silently

        try:
            return await self.redis.exists(key) > 0
        except Exception as e:
            logger.warning("Cache exists check failed", key=key, error=str(e))
            return False

    # Domain-specific methods

    async def get_price(self, pair: str, protocol: str) -> Optional[dict]:
        """Get cached price."""
        key = f"price:{pair}:{protocol}"
        return await self.get(key)

    async def set_price(self, pair: str, protocol: str, price_data: dict):
        """Cache price with 30 second TTL."""
        key = f"price:{pair}:{protocol}"
        await self.set(key, price_data, ttl=30)

    async def get_portfolio(self, user_id: str) -> Optional[dict]:
        """Get cached portfolio."""
        key = f"portfolio:{user_id}"
        return await self.get(key)

    async def set_portfolio(self, user_id: str, portfolio: dict):
        """Cache portfolio with 5 minute TTL."""
        key = f"portfolio:{user_id}"
        await self.set(key, portfolio, ttl=300)

    async def invalidate_portfolio(self, user_id: str):
        """Invalidate portfolio cache after trade."""
        key = f"portfolio:{user_id}"
        await self.delete(key)

    async def get_session_state(self, session_id: str) -> Optional[dict]:
        """Get agent session state."""
        key = f"session:{session_id}"
        return await self.get(key)

    async def set_session_state(self, session_id: str, state: dict):
        """Set agent session state (no TTL - persist until stopped)."""
        key = f"session:{session_id}"
        await self.set(key, state)

    async def delete_session_state(self, session_id: str):
        """Delete agent session state."""
        key = f"session:{session_id}"
        await self.delete(key)


# Global cache manager instance
cache_manager = CacheManager()
