"""
Backfill historical price data from CoinGecko API.

This script fetches 30 days of EGLD price history from CoinGecko
and injects it into the memory collector for immediate use by AI agents.
"""
import asyncio
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Tuple
import httpx

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.services.price_collector_memory import memory_price_collector
import structlog

logger = structlog.get_logger()

# CoinGecko token IDs mapping
COINGECKO_TOKEN_MAP = {
    "EGLD-000000": "elrond-erd-2",
    "WEGLD-bd4d79": "elrond-erd-2",  # Same as EGLD
    "MEX-455c57": "xexchange",
    "USDC-c76f1f": "usd-coin",
    # Add more as needed
}


async def fetch_coingecko_history(
    coingecko_id: str,
    days: int = 30
) -> List[Tuple[datetime, float]]:
    """
    Fetch historical price data from CoinGecko.
    
    Args:
        coingecko_id: CoinGecko token ID (e.g., "elrond-erd-2")
        days: Number of days of history to fetch (max 365 for free API)
        
    Returns:
        List of (timestamp, price) tuples
    """
    url = f"https://api.coingecko.com/api/v3/coins/{coingecko_id}/market_chart"
    params = {
        "vs_currency": "usd",  # Fixed typo: was vs_currency
        "days": days
    }
    
    logger.info("Fetching CoinGecko data", token=coingecko_id, days=days)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()
    
    # Extract prices
    prices = data.get("prices", [])
    
    # Convert to (datetime, price) tuples
    history = []
    for timestamp_ms, price in prices:
        dt = datetime.fromtimestamp(timestamp_ms / 1000)
        history.append((dt, price))
    
    logger.info("Fetched CoinGecko data",
                token=coingecko_id,
                data_points=len(history))
    
    return history


async def backfill_token(token_id: str, days: int = 30):
    """Backfill historical data for a single token."""
    # Get CoinGecko ID
    coingecko_id = COINGECKO_TOKEN_MAP.get(token_id)
    
    if not coingecko_id:
        logger.warning("No CoinGecko mapping for token", token=token_id)
        return
    
    try:
        # Fetch historical data
        history = await fetch_coingecko_history(coingecko_id, days)
        
        if not history:
            logger.warning("No historical data received", token=token_id)
            return
        
        # Inject into memory collector
        memory_price_collector.price_history[token_id] = history
        
        logger.info("Backfilled token",
                   token=token_id,
                   data_points=len(history),
                   start_date=history[0][0].strftime("%Y-%m-%d"),
                   end_date=history[-1][0].strftime("%Y-%m-%d"))
        
        print(f"✅ {token_id}: {len(history)} data points")
        print(f"   Range: {history[0][0].strftime('%Y-%m-%d')} to {history[-1][0].strftime('%Y-%m-%d')}")
        print(f"   Latest price: ${history[-1][1]:.2f}")
        
    except Exception as e:
        logger.error("Backfill failed", token=token_id, error=str(e))
        print(f"❌ {token_id}: {e}")


async def backfill_all_tokens(days: int = 30):
    """Backfill historical data for all tracked tokens."""
    print(f"\n🔄 Backfilling {days} days of historical data from CoinGecko...\n")
    
    tokens = memory_price_collector.tracked_tokens
    
    for token_id in tokens:
        await backfill_token(token_id, days)
        # Rate limiting: 10-15 calls/minute for free tier
        await asyncio.sleep(6)  # 10 calls per minute max
    
    print(f"\n✅ Backfill complete!")
    print(f"\n📊 Summary:")
    for token_id in tokens:
        count = len(memory_price_collector.price_history.get(token_id, []))
        print(f"   {token_id}: {count} data points")


if __name__ == "__main__":
    # Parse arguments
    days = 30
    if len(sys.argv) > 1:
        try:
            days = int(sys.argv[1])
            if days > 365:
                print("⚠️ Warning: CoinGecko free tier limited to 365 days")
                days = 365
        except ValueError:
            print("Usage: python backfill_coingecko.py [days]")
            sys.exit(1)
    
    # Run backfill
    asyncio.run(backfill_all_tokens(days))
