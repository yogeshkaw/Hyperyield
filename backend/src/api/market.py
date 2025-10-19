"""Market data API endpoints."""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from decimal import Decimal

from src.services.xexchange_service import xexchange_service
from src.services.market_monitor import market_monitor

router = APIRouter()


@router.get("/prices/{token_id}")
async def get_token_price(token_id: str):
    """
    Get current price for a specific token.

    Args:
        token_id: Token identifier (e.g., EGLD-000000)
    """
    price = await xexchange_service.get_token_price(token_id)

    if price is None:
        raise HTTPException(status_code=404, detail=f"Token {token_id} not found")

    return {
        "token_id": token_id,
        "price_usd": float(price),
        "source": "xExchange"
    }


@router.get("/pairs")
async def get_all_pairs(
    limit: int = Query(50, ge=1, le=100),
    order_by: str = Query("tvl", regex="^(tvl|volume)$")
):
    """
    Get all trading pairs.

    Args:
        limit: Maximum number of pairs (1-100)
        order_by: Sort by 'tvl' or 'volume'
    """
    pairs = await xexchange_service.get_all_pairs(limit=limit)

    return {
        "pairs": pairs,
        "count": len(pairs)
    }


@router.get("/pairs/{base_token}/{quote_token}")
async def get_pair_data(base_token: str, quote_token: str):
    """
    Get trading pair data.

    Args:
        base_token: Base token ID
        quote_token: Quote token ID
    """
    pair_data = await xexchange_service.get_pair_data(base_token, quote_token)

    if not pair_data:
        raise HTTPException(
            status_code=404,
            detail=f"Pair {base_token}/{quote_token} not found"
        )

    return pair_data


@router.get("/tokens/{token_id}/pairs")
async def get_token_pairs(token_id: str):
    """
    Get all pairs containing a specific token.

    Args:
        token_id: Token identifier
    """
    pairs = await xexchange_service.get_token_pairs(token_id)

    return {
        "token_id": token_id,
        "pairs": pairs,
        "count": len(pairs)
    }


@router.get("/overview")
async def get_market_overview():
    """Get overall market overview and statistics."""
    overview = await xexchange_service.get_market_overview()
    return overview


@router.get("/pulse")
async def get_market_pulse():
    """Get real-time market pulse with health indicators."""
    pulse = await market_monitor.get_market_pulse()
    return pulse


@router.get("/arbitrage/{token_id}")
async def find_arbitrage(
    token_id: str,
    min_profit_percent: float = Query(1.0, ge=0.1, le=100)
):
    """
    Find arbitrage opportunities for a token.

    Args:
        token_id: Token to find arbitrage for
        min_profit_percent: Minimum profit percentage (default 1%)
    """
    opportunities = await xexchange_service.find_arbitrage_opportunities(
        token_id,
        Decimal(str(min_profit_percent))
    )

    return {
        "token_id": token_id,
        "opportunities": opportunities,
        "count": len(opportunities),
        "min_profit_percent": min_profit_percent
    }


@router.get("/opportunities")
async def get_opportunities(
    strategy: str = Query("all", regex="^(all|dca|arbitrage|yield|grid)$"),
    limit: int = Query(10, ge=1, le=50)
):
    """
    Get trading opportunities.

    Args:
        strategy: Filter by strategy type
        limit: Maximum number of opportunities
    """
    # This would integrate with market analysis agent
    # For now, return top arbitrage opportunities

    if strategy in ["all", "arbitrage"]:
        # Get top tokens for arbitrage scan
        top_tokens = ["EGLD-000000", "MEX-455c57", "USDC-c76f1f"]
        all_opportunities = []

        for token in top_tokens:
            opportunities = await xexchange_service.find_arbitrage_opportunities(
                token,
                Decimal("1.0")
            )
            all_opportunities.extend(opportunities[:3])

        # Sort by profit
        all_opportunities.sort(key=lambda x: x["profit_percent"], reverse=True)

        return {
            "strategy": strategy,
            "opportunities": all_opportunities[:limit],
            "count": len(all_opportunities[:limit])
        }

    return {
        "strategy": strategy,
        "opportunities": [],
        "count": 0,
        "message": f"Strategy '{strategy}' opportunities not yet implemented"
    }


@router.post("/monitor/start/{token_id}")
async def start_monitoring(
    token_id: str,
    interval_seconds: int = Query(10, ge=5, le=300),
    alert_threshold_percent: float = Query(5.0, ge=0.1, le=100)
):
    """
    Start monitoring a token's price.

    Args:
        token_id: Token to monitor
        interval_seconds: Check interval (5-300 seconds)
        alert_threshold_percent: Alert threshold (0.1-100%)
    """
    await market_monitor.monitor_token_price(
        token_id,
        interval_seconds,
        Decimal(str(alert_threshold_percent))
    )

    return {
        "status": "monitoring_started",
        "token_id": token_id,
        "interval_seconds": interval_seconds,
        "alert_threshold_percent": alert_threshold_percent
    }


@router.post("/monitor/stop/{token_id}")
async def stop_monitoring(token_id: str):
    """Stop monitoring a token."""
    await market_monitor.stop_monitoring_token(token_id)

    return {
        "status": "monitoring_stopped",
        "token_id": token_id
    }


@router.get("/monitor/status")
async def get_monitoring_status():
    """Get list of currently monitored tokens."""
    monitored = await market_monitor.get_monitored_tokens()

    return {
        "monitored_tokens": monitored,
        "count": len(monitored)
    }
