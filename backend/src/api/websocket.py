"""WebSocket API endpoints for real-time updates."""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import Optional
import structlog
import json

from src.services.websocket_manager import connection_manager

logger = structlog.get_logger()

router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: Optional[str] = Query(None)
):
    """
    Main WebSocket endpoint for real-time updates.

    Client can subscribe to:
    - Price updates for specific tokens
    - Agent status updates
    - Market overview updates
    - Trading pair updates

    Message Protocol:

    Subscribe to prices:
    {
        "type": "subscribe",
        "subscription_type": "price",
        "subscription_id": "EGLD-000000"  // or "*" for all
    }

    Subscribe to agent:
    {
        "type": "subscribe",
        "subscription_type": "agent",
        "subscription_id": "agent_123"
    }

    Subscribe to market:
    {
        "type": "subscribe",
        "subscription_type": "market",
        "subscription_id": "overview"
    }

    Unsubscribe:
    {
        "type": "unsubscribe",
        "subscription_type": "price",
        "subscription_id": "EGLD-000000"
    }

    Ping:
    {
        "type": "ping"
    }

    Response: {"type": "pong", "timestamp": "..."}
    """

    # TODO: Validate token if auth is required
    # if token:
    #     validate_token(token)

    await connection_manager.connect(websocket)

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()

            try:
                message = json.loads(data)
                await connection_manager.handle_message(websocket, message)

            except json.JSONDecodeError:
                await connection_manager.send_personal_message(websocket, {
                    "type": "error",
                    "message": "Invalid JSON format"
                })
            except Exception as e:
                logger.error("websocket_message_error", error=str(e))
                await connection_manager.send_personal_message(websocket, {
                    "type": "error",
                    "message": f"Error processing message: {str(e)}"
                })

    except WebSocketDisconnect:
        connection_manager.disconnect(websocket)
        logger.info("websocket_client_disconnected")

    except Exception as e:
        logger.error("websocket_error", error=str(e))
        connection_manager.disconnect(websocket)


@router.get("/ws/stats")
async def get_websocket_stats():
    """
    Get WebSocket connection statistics.

    Returns current connection counts and message stats.
    """
    return connection_manager.get_stats()
