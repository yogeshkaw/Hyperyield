"""Main FastAPI application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from contextlib import asynccontextmanager
import asyncio
import structlog

from src.config.settings import settings
from src.api import (
    permissions, agents, portfolio, market, transactions, xexchange, multi_dex,
    wallet, demo_transactions, performance, demo_agents, force_trade, agent_control
)
# Temporarily disabled due to SDK version mismatch - not needed for price collection
# from src.api import blockchain
from src.services.database import database, init_db
from src.services.cache import cache_manager
# Dual-write collector: writes to both memory AND database immediately
from src.services.price_collector_dual import dual_collector
from src.services.performance_service import performance_service

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("Starting HyperYield API", version=settings.app_version)

    # Initialize database (optional - controlled by USE_DATABASE setting)
    if settings.use_database and settings.database_url:
        try:
            # Add timeout to prevent hanging on database connection
            async def connect_db():
                await init_db()
                await database.connect()

            await asyncio.wait_for(connect_db(), timeout=10.0)
            logger.info("Database connected", mode="dual-write (memory + database)")
        except asyncio.TimeoutError:
            logger.warning("Database connection timeout - running without database")
            logger.info("Running in MEMORY-ONLY mode (no persistence)")
        except Exception as e:
            logger.warning("Database connection failed - running without database", error=str(e))
            logger.info("Running in MEMORY-ONLY mode (no persistence)")
    else:
        logger.info("Database disabled - running in MEMORY-ONLY mode",
                   use_database=settings.use_database,
                   has_database_url=bool(settings.database_url))

    # Initialize cache (optional - skip if connection fails)
    try:
        await cache_manager.connect()
        logger.info("Redis cache connected")
    except Exception as e:
        logger.warning("Redis connection failed - running without cache", error=str(e))

    # Load historical data from CoinGecko (if needed)
    try:
        from src.services.coingecko_loader import load_historical_data
        logger.info("Loading historical data from CoinGecko...")
        await load_historical_data(days=30)
        logger.info("Historical data loaded successfully")
    except Exception as e:
        logger.warning("Historical data loading failed", error=str(e))
        logger.info("Continuing without historical data - collector will build history over time")

    # Start dual-write price collector (writes to memory + database)
    try:
        await dual_collector.start()
        logger.info(
            "Dual-write price collector started",
            mode="memory + database (database may be unavailable)",
            data_safety="100% in memory",
            storage="Memory + AWS RDS PostgreSQL (when available)"
        )
    except Exception as e:
        logger.warning("Dual-write collector startup issue", error=str(e))
        logger.info("Price collection continuing with memory-only storage")

    # Start performance monitoring
    try:
        await performance_service.start_monitoring()
        logger.info("Performance monitoring started")
    except Exception as e:
        logger.warning("Performance monitoring failed to start", error=str(e))

    yield

    # Shutdown
    logger.info("Shutting down HyperYield API")
    try:
        await performance_service.stop_monitoring()
        logger.info("Performance monitoring stopped")
    except:
        pass
    try:
        await dual_collector.stop()
        logger.info("Dual-write collector stopped gracefully")
    except:
        pass
    try:
        await database.disconnect()
    except:
        pass
    try:
        await cache_manager.disconnect()
    except:
        pass
    logger.info("Cleanup complete")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Biometric-verified AI agent for autonomous DeFi yield farming on MultiversX",
    lifespan=lifespan,
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"] if settings.debug else ["api.hyperyield.io", "api--hyperyield--http--rudro.eu.lttle.host", "localhost"]
)

# Include routers
app.include_router(permissions.router, prefix="/api/permissions", tags=["Permissions"])
app.include_router(agents.router, prefix="/api/agent", tags=["Agents"])
app.include_router(portfolio.router, prefix="/api/portfolio", tags=["Portfolio"])
app.include_router(market.router, prefix="/api/market", tags=["Market"])
app.include_router(transactions.router, prefix="/api/transactions", tags=["Transactions"])
app.include_router(xexchange.router, prefix="/api", tags=["xExchange"])
app.include_router(multi_dex.router, prefix="/api", tags=["Multi-DEX"])

# Demo/Devnet endpoints
app.include_router(wallet.router, prefix="/api/wallet", tags=["Wallet (Demo)"])
app.include_router(demo_transactions.router, prefix="/api/demo/transactions", tags=["Transactions (Demo)"])
app.include_router(performance.router, prefix="/api/performance", tags=["Performance"])
app.include_router(demo_agents.router, prefix="/api/demo/agents", tags=["AI Agents (Demo)"])

# Agent control and monitoring
app.include_router(force_trade.router, prefix="/api", tags=["Force Trade"])
app.include_router(agent_control.router, prefix="/api/agent-control", tags=["Agent Control & Monitoring"])

# Temporarily disabled due to SDK version mismatch - not needed for price collection
# app.include_router(blockchain.router, prefix="/api/blockchain", tags=["Blockchain"])


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": settings.app_version,
        "service": settings.app_name
    }


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "HyperYield API",
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
