"""Database connection and session management."""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from contextlib import asynccontextmanager
from typing import Optional
import structlog

from src.config.settings import settings

logger = structlog.get_logger()

# Base class for models (always needed for model definitions)
Base = declarative_base()

# Create async engine only if database is enabled
engine: Optional[object] = None
async_session_maker: Optional[object] = None

if settings.use_database and settings.database_url:
    engine = create_async_engine(
        settings.database_url.replace("postgresql://", "postgresql+asyncpg://"),
        echo=settings.debug,
        pool_size=20,
        max_overflow=40,
    )

    # Create session maker
    async_session_maker = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    logger.info("Database engine created", mode="dual-write")
else:
    logger.info("Database disabled", mode="memory-only")

# Alias for background tasks that need to create their own sessions
AsyncSessionLocal = async_session_maker


class Database:
    """Database connection manager."""

    def __init__(self):
        self.engine = engine
        self.session_maker = async_session_maker
        self.enabled = settings.use_database and settings.database_url is not None

    async def connect(self):
        """Connect to database."""
        if not self.enabled or self.engine is None:
            logger.info("Database connection skipped - running in memory-only mode")
            return

        try:
            async with self.engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("Database connection established")
        except Exception as e:
            logger.error("Database connection failed", error=str(e))
            raise

    async def disconnect(self):
        """Disconnect from database."""
        if not self.enabled or self.engine is None:
            return

        await self.engine.dispose()
        logger.info("Database connection closed")

    @asynccontextmanager
    async def session(self):
        """Get database session."""
        if not self.enabled or self.session_maker is None:
            raise RuntimeError("Database not enabled - cannot create session")

        async with self.session_maker() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()


# Global database instance
database = Database()


async def init_db():
    """Initialize database tables."""
    if not settings.use_database or engine is None:
        logger.info("Database initialization skipped - running in memory-only mode")
        return

    from src.models import user, permission, session, trade

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    logger.info("Database initialized")


async def get_db():
    """Dependency for getting database session."""
    if not settings.use_database or database.session_maker is None:
        raise RuntimeError("Database not enabled - cannot create session")

    async with database.session() as session:
        yield session
