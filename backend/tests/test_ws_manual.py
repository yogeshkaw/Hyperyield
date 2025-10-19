#!/usr/bin/env python3
"""Manual WebSocket test script"""
import asyncio
import websockets
import json

async def test_websocket():
    uri = "ws://localhost:8000/ws"

    print(f"Connecting to {uri}...")

    try:
        async with websockets.connect(uri) as websocket:
            print("✅ Connected!")

            # Wait for welcome message
            message = await websocket.recv()
            data = json.loads(message)
            print(f"📨 Received: {data}")

            # Subscribe to EGLD price
            print("\n📤 Subscribing to EGLD price...")
            await websocket.send(json.dumps({
                "type": "subscribe",
                "subscription_type": "price",
                "subscription_id": "EGLD-000000"
            }))

            # Wait for confirmation
            message = await websocket.recv()
            data = json.loads(message)
            print(f"📨 Subscription response: {data}")

            # Wait for price updates
            print("\n⏳ Waiting for price updates (60 seconds)...")
            for i in range(60):
                try:
                    message = await asyncio.wait_for(websocket.recv(), timeout=1.0)
                    data = json.loads(message)
                    print(f"📊 Price update: {data}")
                except asyncio.TimeoutError:
                    print(f"  {i+1}s - no update yet...")
                    continue

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_websocket())
