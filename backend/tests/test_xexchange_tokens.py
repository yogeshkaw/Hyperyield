"""Test which tokens work with xExchange GraphQL API"""
import asyncio
import httpx

async def test_tokens():
    query = """
    query chartLatestCompleteValues($series: String!, $metric: String!, $start: String) {
      latestCompleteValues(series: $series, metric: $metric, start: $start) {
        timestamp
        value
        __typename
      }
    }
    """

    headers = {
        "accept": "*/*",
        "content-type": "application/json",
        "origin": "https://xexchange.com",
        "referer": "https://xexchange.com/"
    }

    # Test tokens
    test_tokens = ["EGLD-000000", "WEGLD-bd4d79", "MEX-455c57", "USDC-c76f1f", "WBTC-5349b3"]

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
                print(f"First: {values[0]['timestamp']}, price=${float(values[0]['value']):.2f}")

if __name__ == "__main__":
    asyncio.run(test_tokens())
