"""
xExchange Historical Data Loader

Automatically loads 30 days of historical price data on backend startup.
Uses xExchange GraphQL API for accurate, reliable data.
"""
import asyncio
from datetime import datetime, timedelta
from typing import List, Tuple
import httpx
import structlog

logger = structlog.get_logger()

# xExchange GraphQL endpoint
XEXCHANGE_GRAPHQL_URL = "https://internal-graph.xexchange.com/graphql"


async def fetch_xexchange_history(
    token_id: str,
    days: int = 30
) -> List[Tuple[datetime, float]]:
    """
    Fetch historical price data from xExchange GraphQL API.

    Args:
        token_id: MultiversX token ID (e.g., "EGLD-000000", "MEX-455c57")
        days: Number of days of history to fetch

    Returns:
        List of (timestamp, price) tuples
    """
    # Calculate start timestamp (days ago)
    start_timestamp = int((datetime.utcnow() - timedelta(days=days)).timestamp())

    # GraphQL query
    query = """
    query chartLatestCompleteValues($series: String!, $metric: String!, $start: String) {
      latestCompleteValues(series: $series, metric: $metric, start: $start) {
        timestamp
        value
        __typename
      }
    }
    """

    variables = {
        "series": token_id,
        "metric": "priceUSD",
        "start": str(start_timestamp)
    }

    headers = {
        "accept": "*/*",
        "accept-language": "en-US,en;q=0.9",
        "content-type": "application/json",
        "origin": "https://xexchange.com",
        "referer": "https://xexchange.com/"
    }

    logger.info("Fetching xExchange data", token=token_id, days=days)

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            XEXCHANGE_GRAPHQL_URL,
            json={"query": query, "variables": variables},
            headers=headers
        )
        response.raise_for_status()
        data = response.json()

    # Extract price data
    values = data.get("data", {}).get("latestCompleteValues", [])

    # Convert to (datetime, price) tuples
    history = []
    for item in values:
        timestamp_str = item["timestamp"]
        price = float(item["value"])

        # Parse timestamp string (format: "YYYY-MM-DD HH:MM:SS")
        dt = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
        history.append((dt, price))

    logger.info("Fetched xExchange data",
                token=token_id,
                data_points=len(history))

    return history


async def load_token_history(token_id: str, days: int = 30) -> bool:
    """
    Load historical data for a single token into memory collector.

    Args:
        token_id: MultiversX token ID (e.g., "EGLD-000000")
        days: Number of days to load

    Returns:
        True if successful, False otherwise
    """
    try:
        # Special case: EGLD-000000 doesn't have historical data in xExchange API
        # Use WEGLD-bd4d79 instead (wrapped EGLD, same price)
        query_token = "WEGLD-bd4d79" if token_id == "EGLD-000000" else token_id

        # Fetch historical data from xExchange
        history = await fetch_xexchange_history(query_token, days)

        if not history:
            logger.warning("No historical data received", token=token_id, query_token=query_token)
            return False

        # Import memory collector
        from src.services.price_collector_memory import memory_price_collector

        # Inject into memory collector
        memory_price_collector.price_history[token_id] = history

        logger.info("Loaded token history",
                   token=token_id,
                   data_points=len(history),
                   start_date=history[0][0].strftime("%Y-%m-%d"),
                   end_date=history[-1][0].strftime("%Y-%m-%d"))

        return True

    except Exception as e:
        logger.error("Failed to load token history", token=token_id, error=str(e))
        return False


async def load_historical_data(days: int = 30):
    """
    Load historical data for all tracked tokens.

    This function is called during backend startup to populate
    the memory collector with historical price data.

    Args:
        days: Number of days to load (default: 30)
    """
    from src.services.price_collector_memory import memory_price_collector

    logger.info("Starting historical data load", days=days, tokens=len(memory_price_collector.tracked_tokens))

    success_count = 0

    for token_id in memory_price_collector.tracked_tokens:
        if await load_token_history(token_id, days):
            success_count += 1

        # Rate limiting: 10-15 calls/minute for free tier
        await asyncio.sleep(6)  # 10 calls per minute max

    logger.info("Historical data load complete",
                successful=success_count,
                total=len(memory_price_collector.tracked_tokens))
