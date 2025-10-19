"""
Test WebSocket functionality
"""
import pytest
import asyncio
import json
from fastapi.testclient import TestClient
from fastapi.websockets import WebSocket

# These tests require the full app to be running
# Run manually with: pytest tests/test_websocket.py -v


def test_websocket_connection():
    """Test basic WebSocket connection"""
    from src.main import app

    client = TestClient(app)

    with client.websocket_connect("/ws") as websocket:
        # Should receive welcome message
        data = websocket.receive_json()
        assert data["type"] == "connected"
        assert "Connected to HyperYield WebSocket" in data["message"]


def test_websocket_ping_pong():
    """Test ping/pong heartbeat"""
    from src.main import app

    client = TestClient(app)

    with client.websocket_connect("/ws") as websocket:
        # Skip welcome message
        websocket.receive_json()

        # Send ping
        websocket.send_json({"type": "ping"})

        # Should receive pong
        data = websocket.receive_json()
        assert data["type"] == "pong"


def test_price_subscription():
    """Test price subscription"""
    from src.main import app

    client = TestClient(app)

    with client.websocket_connect("/ws") as websocket:
        # Skip welcome message
        websocket.receive_json()

        # Subscribe to EGLD price
        websocket.send_json({
            "type": "subscribe",
            "subscription_type": "price",
            "subscription_id": "EGLD-000000"
        })

        # Should receive confirmation
        data = websocket.receive_json()
        assert data["type"] == "subscription_confirmed"
        assert data["subscription_type"] == "price"
        assert data["subscription_id"] == "EGLD-000000"


def test_agent_subscription():
    """Test agent subscription"""
    from src.main import app

    client = TestClient(app)

    with client.websocket_connect("/ws") as websocket:
        # Skip welcome message
        websocket.receive_json()

        # Subscribe to agent
        websocket.send_json({
            "type": "subscribe",
            "subscription_type": "agent",
            "subscription_id": "test_agent_123"
        })

        # Should receive confirmation
        data = websocket.receive_json()
        assert data["type"] == "subscription_confirmed"
        assert data["subscription_type"] == "agent"


def test_invalid_json():
    """Test invalid JSON handling"""
    from src.main import app

    client = TestClient(app)

    with client.websocket_connect("/ws") as websocket:
        # Skip welcome message
        websocket.receive_json()

        # Send invalid JSON
        websocket.send_text("invalid json {")

        # Should receive error
        data = websocket.receive_json()
        assert data["type"] == "error"
        assert "Invalid JSON" in data["message"]


def test_unsubscribe():
    """Test unsubscribe functionality"""
    from src.main import app

    client = TestClient(app)

    with client.websocket_connect("/ws") as websocket:
        # Skip welcome message
        websocket.receive_json()

        # Subscribe
        websocket.send_json({
            "type": "subscribe",
            "subscription_type": "price",
            "subscription_id": "EGLD-000000"
        })
        websocket.receive_json()  # confirmation

        # Unsubscribe
        websocket.send_json({
            "type": "unsubscribe",
            "subscription_type": "price",
            "subscription_id": "EGLD-000000"
        })

        # Connection should remain open
        websocket.send_json({"type": "ping"})
        data = websocket.receive_json()
        assert data["type"] == "pong"


def test_get_stats():
    """Test stats retrieval"""
    from src.main import app

    client = TestClient(app)

    with client.websocket_connect("/ws") as websocket:
        # Skip welcome message
        websocket.receive_json()

        # Request stats
        websocket.send_json({"type": "get_stats"})

        # Should receive stats
        data = websocket.receive_json()
        assert data["type"] == "stats"
        assert "data" in data
        assert "active_connections" in data["data"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
