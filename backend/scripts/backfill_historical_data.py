#!/usr/bin/env python3
"""
Backfill historical price data from CoinGecko API.

This script fetches historical price data for supported tokens and stores
them in the database for chart display and AI agent training.

Usage:
    python scripts/backfill_historical_data.py --days 90
    python scripts/backfill_historical_data.py --days 365 --tokens EGLD MEX
"""

import asyncio
import argparse
import sys
from pathlib import Path
from datetime import datetime, timedelta
from decimal import Decimal
import httpx
import structlog

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.services.database import async_session_maker
from src.models.price_history import TokenPriceHistory
from sqlalchemy import select

logger = structlog.get_logger()


# Token mapping: Your token ID -> CoinGecko ID
TOKEN_MAPPING = {
    "EGLD-000000": "elrond-erd-2",
    "WEGLD-bd4d79": "elrond-erd-2",  # Use EGLD price for WEGLD
    "MEX-455c57": "maiar-dex",
}


async def fetch_coingecko_history(
    coingecko_id: str,
    days: int = 90,
    vs_currency: str = "usd"
) -> list:
    """
    Fetch historical price data from CoinGecko.

    Args:
        coingecko_id: CoinGecko coin ID (e.g., "elrond-erd-2")
        days: Number of days of history (max 365 for free tier)
        vs_currency: Currency to get prices in (default: USD)

    Returns:
        List of (timestamp, price) tuples
    """
    url = f"https://api.coingecko.com/api/v3/coins/{coingecko_id}/market_chart"
    params = {
        "vs_currency": vs_currency,
        "days": days
        # Note: CoinGecko free tier doesn't support "interval" parameter anymore
        # Data granularity is automatic based on days:
        # - 1 day: 5 minute intervals
        # - 2-90 days: hourly intervals
        # - 90+ days: daily intervals
    }

    logger.info("Fetching CoinGecko data",
                coin=coingecko_id,
                days=days)

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            if "prices" not in data:
                logger.error("No prices in response", data=data)
                return []

            prices = data["prices"]
            logger.info("CoinGecko data fetched",
                       coin=coingecko_id,
                       data_points=len(prices))

            # Convert to (timestamp, price) tuples
            # CoinGecko returns [timestamp_ms, price]
            return [(ts / 1000, price) for ts, price in prices]

    except Exception as e:
        logger.error("Failed to fetch CoinGecko data",
                    coin=coingecko_id,
                    error=str(e))
        return []


async def backfill_token(
    token_id: str,
    coingecko_id: str,
    days: int = 90,
    dry_run: bool = False
) -> dict:
    """
    Backfill historical data for a single token.

    Args:
        token_id: Your token identifier (e.g., "EGLD-000000")
        coingecko_id: CoinGecko coin ID
        days: Number of days to backfill
        dry_run: If True, don't actually insert data

    Returns:
        Dictionary with statistics
    """
    logger.info("Starting backfill",
                token=token_id,
                coingecko_id=coingecko_id,
                days=days,
                dry_run=dry_run)

    # Fetch historical data
    historical_data = await fetch_coingecko_history(coingecko_id, days)

    if not historical_data:
        logger.warning("No data fetched", token=token_id)
        return {
            "token_id": token_id,
            "fetched": 0,
            "inserted": 0,
            "skipped": 0,
            "errors": 0
        }

    stats = {
        "token_id": token_id,
        "fetched": len(historical_data),
        "inserted": 0,
        "skipped": 0,
        "errors": 0
    }

    if dry_run:
        logger.info("DRY RUN - would insert data points",
                   token=token_id,
                   count=len(historical_data))
        stats["inserted"] = len(historical_data)
        return stats

    # Get database session
    async with async_session_maker() as session:
        try:
            for timestamp_unix, price in historical_data:
                timestamp = datetime.fromtimestamp(timestamp_unix)

                # Check if data point already exists
                result = await session.execute(
                    select(TokenPriceHistory).where(
                        TokenPriceHistory.token_id == token_id,
                        TokenPriceHistory.timestamp == timestamp
                    )
                )
                existing = result.scalar_one_or_none()

                if existing:
                    stats["skipped"] += 1
                    continue

                # Insert new data point
                try:
                    price_history = TokenPriceHistory(
                        token_id=token_id,
                        price_usd=Decimal(str(price)),
                        timestamp=timestamp,
                        source="coingecko_backfill",
                        volume_24h=None  # CoinGecko doesn't provide volume in this endpoint
                    )

                    session.add(price_history)
                    stats["inserted"] += 1

                except Exception as e:
                    logger.error("Failed to insert data point",
                               token=token_id,
                               timestamp=timestamp,
                               error=str(e))
                    stats["errors"] += 1

            # Commit all inserts
            await session.commit()

            logger.info("Backfill complete",
                       token=token_id,
                       fetched=stats["fetched"],
                       inserted=stats["inserted"],
                       skipped=stats["skipped"],
                       errors=stats["errors"])

            return stats

        except Exception as e:
            await session.rollback()
            logger.error("Backfill failed",
                        token=token_id,
                        error=str(e))
            stats["errors"] = stats["fetched"]
            return stats


async def backfill_all(
    tokens: list = None,
    days: int = 90,
    dry_run: bool = False
) -> dict:
    """
    Backfill historical data for all supported tokens.

    Args:
        tokens: List of token IDs to backfill (None = all)
        days: Number of days to backfill
        dry_run: If True, don't actually insert data

    Returns:
        Dictionary with overall statistics
    """
    if tokens is None:
        tokens = list(TOKEN_MAPPING.keys())
    else:
        # Validate tokens
        invalid = [t for t in tokens if t not in TOKEN_MAPPING]
        if invalid:
            logger.error("Invalid tokens requested",
                        invalid=invalid,
                        supported=list(TOKEN_MAPPING.keys()))
            return {"error": f"Invalid tokens: {invalid}"}

    logger.info("Starting backfill for all tokens",
                tokens=tokens,
                days=days,
                dry_run=dry_run)

    overall_stats = {
        "tokens_processed": 0,
        "total_fetched": 0,
        "total_inserted": 0,
        "total_skipped": 0,
        "total_errors": 0,
        "token_stats": []
    }

    for token_id in tokens:
        coingecko_id = TOKEN_MAPPING[token_id]

        stats = await backfill_token(
            token_id=token_id,
            coingecko_id=coingecko_id,
            days=days,
            dry_run=dry_run
        )

        overall_stats["tokens_processed"] += 1
        overall_stats["total_fetched"] += stats["fetched"]
        overall_stats["total_inserted"] += stats["inserted"]
        overall_stats["total_skipped"] += stats["skipped"]
        overall_stats["total_errors"] += stats["errors"]
        overall_stats["token_stats"].append(stats)

        # Be nice to CoinGecko API (rate limiting)
        await asyncio.sleep(1.5)

    logger.info("Backfill complete for all tokens", stats=overall_stats)
    return overall_stats


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Backfill historical price data from CoinGecko"
    )
    parser.add_argument(
        "--days",
        type=int,
        default=90,
        help="Number of days to backfill (default: 90, max: 365)"
    )
    parser.add_argument(
        "--tokens",
        nargs="+",
        default=None,
        help="Specific tokens to backfill (default: all supported)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Don't actually insert data, just show what would be done"
    )
    parser.add_argument(
        "--list-tokens",
        action="store_true",
        help="List supported tokens and exit"
    )

    args = parser.parse_args()

    # List tokens
    if args.list_tokens:
        print("\n📊 Supported Tokens for Backfill:\n")
        for token_id, coingecko_id in TOKEN_MAPPING.items():
            print(f"  {token_id:20} → {coingecko_id}")
        print(f"\nTotal: {len(TOKEN_MAPPING)} tokens\n")
        return

    # Validate days
    if args.days < 1:
        print("❌ Error: days must be at least 1")
        sys.exit(1)
    if args.days > 365:
        print("⚠️  Warning: CoinGecko free tier supports max 365 days")
        args.days = 365

    # Run backfill
    print(f"\n🚀 Starting Backfill")
    print(f"   Days: {args.days}")
    print(f"   Tokens: {args.tokens or 'all supported'}")
    print(f"   Dry run: {args.dry_run}")
    print()

    stats = asyncio.run(backfill_all(
        tokens=args.tokens,
        days=args.days,
        dry_run=args.dry_run
    ))

    if "error" in stats:
        print(f"\n❌ Error: {stats['error']}\n")
        sys.exit(1)

    # Print results
    print(f"\n✅ Backfill Complete!\n")
    print(f"📊 Summary:")
    print(f"   Tokens processed: {stats['tokens_processed']}")
    print(f"   Total fetched: {stats['total_fetched']}")
    print(f"   Total inserted: {stats['total_inserted']}")
    print(f"   Total skipped: {stats['total_skipped']}")
    print(f"   Total errors: {stats['total_errors']}")
    print()

    print(f"📋 Per-Token Stats:")
    for token_stat in stats["token_stats"]:
        print(f"   {token_stat['token_id']:20} → "
              f"fetched: {token_stat['fetched']:4}, "
              f"inserted: {token_stat['inserted']:4}, "
              f"skipped: {token_stat['skipped']:4}")
    print()

    if args.dry_run:
        print("ℹ️  This was a dry run. No data was actually inserted.")
        print("   Run without --dry-run to actually insert data.")
        print()


if __name__ == "__main__":
    main()
