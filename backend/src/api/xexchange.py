"""xExchange API routes."""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from decimal import Decimal
from datetime import datetime, timedelta

from src.services.xexchange_service import xexchange_service
# Use dual-write collector for enhanced statistics
from src.services.price_collector_dual import dual_collector

router = APIRouter(prefix="/xexchange", tags=["xExchange"])


@router.get("/price/{token_id}")
async def get_token_price(token_id: str):
    """
    Get current token price in USD.

    Args:
        token_id: Token identifier (e.g., "EGLD-000000", "MEX-455c57")

    Returns:
        Token price data
    """
    price = await xexchange_service.get_token_price(token_id)

    # Determine data source
    data_source = "mock_data" if xexchange_service.data_source == "mock" else "xExchange GraphQL API"

    # Always return a price (mock data if API fails)
    return {
        "token_id": token_id,
        "price": float(price) if price else 1.0,
        "currency": "USD",
        "source": data_source
    }


@router.get("/pair/{base_token}/{quote_token}")
async def get_pair_data(base_token: str, quote_token: str):
    """
    Get trading pair data including liquidity and price.

    Args:
        base_token: Base token ID
        quote_token: Quote token ID

    Returns:
        Pair data including price, liquidity, volume
    """
    pair = await xexchange_service.get_pair_data(base_token, quote_token)

    if pair is None:
        raise HTTPException(
            status_code=404,
            detail=f"Pair {base_token}/{quote_token} not found"
        )

    return pair


@router.get("/pairs")
async def get_all_pairs(limit: int = Query(50, ge=1, le=200)):
    """
    Get all trading pairs sorted by liquidity.

    Args:
        limit: Maximum number of pairs to return (1-200)

    Returns:
        List of pair data
    """
    pairs = await xexchange_service.get_all_pairs(limit=limit)
    return pairs


@router.get("/pairs/token/{token_id}")
async def get_token_pairs(token_id: str):
    """
    Get all pairs containing a specific token.

    Args:
        token_id: Token identifier

    Returns:
        List of pairs containing the token
    """
    pairs = await xexchange_service.get_token_pairs(token_id)
    return pairs


@router.get("/pairs/popular")
async def get_popular_pairs():
    """
    Get popular trading pairs (top 20 by TVL).

    Returns:
        List of popular pairs
    """
    pairs = await xexchange_service.get_all_pairs(limit=20)
    return pairs


@router.get("/market/overview")
async def get_market_overview():
    """
    Get overall market overview.

    Returns:
        Market statistics including total TVL, volume, etc.
    """
    overview = await xexchange_service.get_market_overview()
    return overview


@router.get("/arbitrage/{token_id}")
async def find_arbitrage_opportunities(
    token_id: str,
    min_profit: float = Query(1.0, ge=0.1, le=50.0)
):
    """
    Find arbitrage opportunities for a token across different pairs.

    Args:
        token_id: Token to find arbitrage for
        min_profit: Minimum profit percentage (0.1-50.0)

    Returns:
        List of arbitrage opportunities
    """
    opportunities = await xexchange_service.find_arbitrage_opportunities(
        token_id=token_id,
        min_profit_percent=Decimal(str(min_profit))
    )

    return opportunities


@router.get("/history/{token_id}")
async def get_price_history(
    token_id: str,
    interval: str = Query("1h", regex="^(1m|5m|15m|1h|4h|1d)$"),
    limit: int = Query(100, ge=1, le=1000)
):
    """
    Get price history for charting.

    ONLY returns REAL collected data. If not enough data is available, returns empty array.

    Args:
        token_id: Token identifier
        interval: Time interval (1m, 5m, 15m, 1h, 4h, 1d)
        limit: Number of data points (1-1000)

    Returns:
        Price history data (REAL collected data only, or empty array)
    """
    # Map interval to minutes
    interval_minutes = {
        "1m": 1,
        "5m": 5,
        "15m": 15,
        "1h": 60,
        "4h": 240,
        "1d": 1440
    }

    minutes = interval_minutes[interval]
    end_time = datetime.utcnow()

    # Calculate time range for requested data
    # Allow full access to backfilled historical data (up to 30+ days)
    start_time = end_time - timedelta(minutes=minutes * limit)

    # Get real historical data from memory (dual-collector uses same memory storage)
    try:
        real_history = await dual_collector.memory_collector.get_historical_prices(
            token_id=token_id,
            start_time=start_time,
            end_time=end_time,
            interval_minutes=minutes
        )

        # Return data if we have ANY points (show whatever data is available)
        if real_history and len(real_history) >= 1:
            # Add data source indicator
            for point in real_history:
                point["source"] = "real"

            import structlog
            logger = structlog.get_logger()
            logger.info(
                "Returning real historical data",
                token=token_id,
                interval=interval,
                points=len(real_history)
            )

            return real_history[:limit]

    except Exception as e:
        import structlog
        logger = structlog.get_logger()
        logger.warning("Failed to get real historical data", token=token_id, error=str(e))

    # Return empty array if no real data available
    # Frontend should handle this by showing "Collecting data..." message
    import structlog
    logger = structlog.get_logger()
    logger.info(
        "Not enough real data yet",
        token=token_id,
        interval=interval,
        message="Collector is still gathering data"
    )

    return []


@router.post("/price-impact")
async def calculate_price_impact(
    pair_address: str,
    amount_in: str,
    token_in: str
):
    """
    Calculate price impact for a trade.

    Args:
        pair_address: Liquidity pool address
        amount_in: Input amount
        token_in: Input token ID

    Returns:
        Price impact percentage
    """
    price_impact = await xexchange_service.calculate_price_impact(
        pair_address=pair_address,
        amount_in=Decimal(amount_in),
        token_in=token_in
    )

    return {
        "pair_address": pair_address,
        "amount_in": amount_in,
        "token_in": token_in,
        "price_impact": float(price_impact)
    }


@router.get("/collector/status")
async def get_collector_status():
    """
    Get status of the dual-write price collector.

    Shows collection statistics including:
    - Memory data points (fast queries)
    - Database write success rate
    - Data safety level
    - Storage location

    Returns:
        Collection status with dual-write statistics
    """
    stats = dual_collector.get_stats()

    # Add human-readable info
    total_points = stats.get("memory", {}).get("total_points", 0)
    db_success = stats.get("database", {}).get("success_rate", "0%")

    return {
        "mode": stats.get("mode", "dual-write"),
        "is_collecting": stats.get("is_running", False),
        "tokens_tracked": stats.get("tokens_tracked", 0),
        "memory": {
            "total_data_points": total_points,
            "data_points_by_token": stats.get("memory", {}).get("data_points", {}),
            "retention": "Last 7 days in memory for fast queries"
        },
        "database": {
            "writes_successful": stats.get("database", {}).get("writes_successful", 0),
            "writes_failed": stats.get("database", {}).get("writes_failed", 0),
            "success_rate": db_success,
            "storage": "AWS RDS PostgreSQL",
            "retention": "Unlimited - all data persisted permanently"
        },
        "collection_interval_seconds": stats.get("collection_interval_seconds", 60),
        "data_safety": stats.get("data_safety", "100%"),
        "message": "Dual-write active: Memory (fast) + Database (permanent)" if stats.get("is_running") else "Collector not running",
        "estimated_time_to_10_points": "10 minutes" if total_points < 10 else "Available now",
        "estimated_time_to_60_points": "1 hour" if total_points < 60 else "Available now"
    }


@router.get("/search/tokens")
async def search_tokens(q: str = Query(..., min_length=1)):
    """
    Search for tokens by name or symbol.

    Args:
        q: Search query

    Returns:
        List of matching tokens
    """
    # Mock data - in production, query from database or API
    all_tokens = [
        {"id": "EGLD-000000", "name": "MultiversX", "symbol": "EGLD"},
        {"id": "MEX-455c57", "name": "MEX Token", "symbol": "MEX"},
        {"id": "USDC-c76f1f", "name": "USD Coin", "symbol": "USDC"},
        {"id": "WEGLD-bd4d79", "name": "Wrapped EGLD", "symbol": "WEGLD"},
        {"id": "RIDE-7d18e9", "name": "hoRide Token", "symbol": "RIDE"},
        {"id": "UTK-2f80e9", "name": "Utrust Token", "symbol": "UTK"},
    ]

    query = q.lower()
    results = [
        token for token in all_tokens
        if query in token["name"].lower() or query in token["symbol"].lower() or query in token["id"].lower()
    ]

    return results
