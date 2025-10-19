"""Multi-DEX API endpoints."""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from decimal import Decimal

from src.services.multi_dex_router import multi_dex_router
from src.services.xexchange_service import xexchange_service
from src.services.jewelswap_service import jewelswap_service
from src.services.autoscale_service import autoscale_service

router = APIRouter(prefix="/multi-dex", tags=["Multi-DEX"])


@router.get("/best-price")
async def get_best_price(
    token_in: str = Query(..., description="Input token ID"),
    token_out: str = Query(..., description="Output token ID"),
    amount_in: float = Query(..., description="Input amount")
):
    """
    Find best price across all DEXes (xExchange, JewelSwap, Autoscale).

    Returns the DEX with the best output amount for a given swap.
    """
    result = await multi_dex_router.get_best_price(
        token_in,
        token_out,
        Decimal(str(amount_in))
    )

    if not result.get("found"):
        raise HTTPException(
            status_code=404,
            detail=result.get("error", "No routes found")
        )

    return result


@router.get("/arbitrage/{token_id}")
async def find_cross_dex_arbitrage(
    token_id: str,
    min_profit: float = Query(0.5, ge=0.1, le=50.0, description="Minimum profit %")
):
    """
    Find cross-DEX arbitrage opportunities.

    Detects price differences for the same token across different DEXes.
    Example: Buy EGLD on JewelSwap at $62.00, sell on xExchange at $62.50.
    """
    opportunities = await multi_dex_router.find_cross_dex_arbitrage(
        token_id,
        Decimal(str(min_profit))
    )

    return {
        "token": token_id,
        "opportunities": opportunities,
        "count": len(opportunities),
        "best_profit": opportunities[0]["profit_percent"] if opportunities else 0
    }


@router.get("/liquidity/{token_a}/{token_b}")
async def get_aggregated_liquidity(
    token_a: str,
    token_b: str
):
    """
    Get aggregated liquidity across all DEXes for a token pair.

    Shows TVL, volume, and market share breakdown by DEX.
    """
    result = await multi_dex_router.aggregate_liquidity(token_a, token_b)

    if "error" in result:
        raise HTTPException(
            status_code=500,
            detail=result["error"]
        )

    return result


@router.get("/best-yield")
async def get_best_yield(
    token_a: str = Query(..., description="First token ID"),
    token_b: str = Query(..., description="Second token ID"),
    amount_a: float = Query(..., description="Amount of token A"),
    amount_b: float = Query(..., description="Amount of token B")
):
    """
    Find best yield opportunity for liquidity provision.

    Compares APY across:
    - xExchange (standard pools)
    - Autoscale (optimized concentrated liquidity)

    Returns the DEX with highest estimated APY.
    """
    result = await multi_dex_router.get_best_yield_opportunity(
        token_a,
        token_b,
        Decimal(str(amount_a)),
        Decimal(str(amount_b))
    )

    if not result.get("found"):
        raise HTTPException(
            status_code=404,
            detail=result.get("error", "No yield opportunities found")
        )

    return result


@router.get("/market-overview")
async def get_multi_dex_overview():
    """
    Get comprehensive market overview across all DEXes.

    Aggregates:
    - Total TVL across all DEXes
    - Total 24h volume
    - Per-DEX breakdown
    - Active pair counts
    """
    overview = await multi_dex_router.get_market_overview()

    if "error" in overview:
        raise HTTPException(
            status_code=500,
            detail=overview["error"]
        )

    return overview


@router.get("/dexes")
async def list_supported_dexes():
    """
    List all supported DEXes with their characteristics.
    """
    return {
        "dexes": [
            {
                "name": "xExchange",
                "description": "Largest DEX on MultiversX",
                "features": [
                    "High liquidity",
                    "Established tokens",
                    "WEGLD pairs",
                    "Lowest slippage"
                ],
                "best_for": ["Large trades", "Popular tokens", "Low slippage"],
                "router": settings.xexchange_router if 'settings' in globals() else "erd1qqqqqqqqqqqqqpgqq66xk9gfr4esuhem3jru86wg5hvp33a62jps2fy57p"
            },
            {
                "name": "JewelSwap",
                "description": "Community-driven DEX",
                "features": [
                    "Emerging tokens",
                    "Meme coins",
                    "Lower barriers to entry",
                    "Community governance"
                ],
                "best_for": ["New tokens", "Meme coins", "Early opportunities"],
                "router": settings.jewelswap_router if 'settings' in globals() else "erd1qqqqqqqqqqqqqpgqeel2kumf0r8ffyhth7pqdujjat9nx0862jps0wcp0k"
            },
            {
                "name": "Autoscale",
                "description": "Yield optimization protocol",
                "features": [
                    "Concentrated liquidity",
                    "Dynamic fees",
                    "Automated strategies",
                    "Higher APY"
                ],
                "best_for": ["Yield farming", "LP optimization", "Higher returns"],
                "router": settings.autoscale_router if 'settings' in globals() else "erd1qqqqqqqqqqqqqpgquu5rsa4ee6l4azz6vdu4hjp9g2qajpjz2jps3ntl0f"
            }
        ]
    }


@router.get("/compare-prices/{token_id}")
async def compare_token_prices(token_id: str):
    """
    Compare token price across all DEXes.

    Shows price differences and potential arbitrage.
    """
    prices = {}

    # xExchange
    try:
        xex_price = await xexchange_service.get_token_price(token_id)
        if xex_price:
            prices["xExchange"] = float(xex_price)
    except Exception:
        pass

    # JewelSwap
    try:
        js_price = await jewelswap_service.get_token_price(token_id)
        if js_price:
            prices["JewelSwap"] = float(js_price)
    except Exception:
        pass

    # Autoscale
    try:
        as_price = await autoscale_service.get_token_price(token_id)
        if as_price:
            prices["Autoscale"] = float(as_price)
    except Exception:
        pass

    if not prices:
        raise HTTPException(
            status_code=404,
            detail=f"Token {token_id} not found on any DEX"
        )

    # Calculate spread
    if len(prices) > 1:
        price_list = list(prices.values())
        max_price = max(price_list)
        min_price = min(price_list)
        spread_percent = ((max_price - min_price) / min_price) * 100 if min_price > 0 else 0
    else:
        spread_percent = 0

    return {
        "token": token_id,
        "prices": prices,
        "spread_percent": round(spread_percent, 2),
        "best_buy": min(prices, key=prices.get) if prices else None,
        "best_sell": max(prices, key=prices.get) if prices else None
    }
