"""Test xExchange GraphQL API"""
import asyncio
import httpx
from datetime import datetime, timedelta

async def test_xexchange():
    # Use a known good timestamp (September 2024, 30 days before October 2024)
    # System clock is wrong (2025) so use hardcoded value
    start_timestamp = 1726704000  # September 19, 2024

    query = """
    query chartLatestCompleteValues($series: String!, $metric: String!, $start: String) {
      latestCompleteValues(series: $series, metric: $metric, start: $start) {
        timestamp
        value
        __typename
      }
    }
    """

    # Test multiple tokens
    test_tokens = ["EGLD-000000", "WEGLD-bd4d79", "MEX-455c57", "USDC-c76f1f"]

    for token in test_tokens:
        variables = {
            "series": token,
            "metric": "priceUSD",
            "start": "1758239066"
        }

        print(f"\n=== Testing {token} ===")
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://internal-graph.xexchange.com/graphql",
                json={"query": query, "variables": variables},
                headers=headers
            )
            data = response.json()
            values = data.get("data", {}).get("latestCompleteValues", [])
            print(f"Data points: {len(values)}")
            if values:
                print(f"First: {values[0]['timestamp']}, price=${values[0]['value']}")

    return

    headers = {
        "accept": "*/*",
        "content-type": "application/json",
        "origin": "https://xexchange.com",
        "referer": "https://xexchange.com/"
    }

    print(f"Fetching EGLD data (start timestamp: {start_timestamp})...")

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            "https://internal-graph.xexchange.com/graphql",
            json={"query": query, "variables": variables},
            headers=headers
        )
        print(f"Status: {response.status_code}")
        data = response.json()

        values = data.get("data", {}).get("latestCompleteValues", [])
        print(f"Data points: {len(values)}")

        if values:
            print(f"First: timestamp={values[0]['timestamp']}, price=${values[0]['value']}")
            print(f"Last: timestamp={values[-1]['timestamp']}, price=${values[-1]['value']}")
        else:
            print("No data received!")
            print("Response:", data)

if __name__ == "__main__":
    asyncio.run(test_xexchange())
