"""WebSocket connection manager for real-time updates."""
import asyncio
import json
from typing import Dict, Set, Optional, Any, List
from datetime import datetime
from fastapi import WebSocket, WebSocketDisconnect
import structlog

logger = structlog.get_logger()


class ConnectionManager:
    """Manages WebSocket connections and broadcasts."""

    def __init__(self):
        # Active connections by type
        self.price_connections: Set[WebSocket] = set()
        self.agent_connections: Dict[str, Set[WebSocket]] = {}  # agent_id -> connections
        self.market_connections: Set[WebSocket] = set()
        self.all_connections: Set[WebSocket] = set()

        # Subscription tracking
        self.subscriptions: Dict[WebSocket, Dict[str, Set[str]]] = {}  # ws -> {type: {ids}}

        # Connection metadata
        self.connection_metadata: Dict[WebSocket, Dict[str, Any]] = {}

        # Stats
        self.total_connections = 0
        self.total_messages_sent = 0
        self.total_messages_received = 0

    async def connect(self, websocket: WebSocket, connection_type: str = "general"):
        """Accept and register a new WebSocket connection."""
        await websocket.accept()

        self.all_connections.add(websocket)
        self.subscriptions[websocket] = {
            "prices": set(),
            "agents": set(),
            "markets": set(),
            "pairs": set()
        }

        self.connection_metadata[websocket] = {
            "connected_at": datetime.utcnow().isoformat(),
            "type": connection_type,
            "ip": websocket.client.host if websocket.client else "unknown"
        }

        self.total_connections += 1

        logger.info(
            "websocket_connected",
            type=connection_type,
            total_active=len(self.all_connections),
            total_ever=self.total_connections
        )

        # Send welcome message
        await self.send_personal_message(websocket, {
            "type": "connected",
            "message": "Connected to HyperYield WebSocket",
            "timestamp": datetime.utcnow().isoformat(),
            "server_time": datetime.utcnow().isoformat()
        })

    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        # Remove from all subscription sets
        if websocket in self.subscriptions:
            subs = self.subscriptions[websocket]

            # Remove from price connections if subscribed
            if subs.get("prices"):
                self.price_connections.discard(websocket)

            # Remove from agent connections
            for agent_id in subs.get("agents", set()):
                if agent_id in self.agent_connections:
                    self.agent_connections[agent_id].discard(websocket)
                    if not self.agent_connections[agent_id]:
                        del self.agent_connections[agent_id]

            # Remove from market connections
            if subs.get("markets"):
                self.market_connections.discard(websocket)

            del self.subscriptions[websocket]

        # Remove from all connections
        self.all_connections.discard(websocket)

        # Remove metadata
        if websocket in self.connection_metadata:
            del self.connection_metadata[websocket]

        logger.info(
            "websocket_disconnected",
            remaining_connections=len(self.all_connections)
        )

    async def send_personal_message(self, websocket: WebSocket, message: dict):
        """Send a message to a specific connection."""
        try:
            await websocket.send_json(message)
            self.total_messages_sent += 1
        except Exception as e:
            logger.error("failed_to_send_message", error=str(e))
            self.disconnect(websocket)

    async def broadcast_to_all(self, message: dict):
        """Broadcast a message to all connections."""
        disconnected = set()

        for connection in self.all_connections.copy():
            try:
                await connection.send_json(message)
                self.total_messages_sent += 1
            except Exception as e:
                logger.warning("broadcast_failed", error=str(e))
                disconnected.add(connection)

        # Clean up disconnected clients
        for conn in disconnected:
            self.disconnect(conn)

    async def broadcast_price_update(self, token_id: str, price: float, metadata: Optional[dict] = None):
        """Broadcast price update to subscribed clients."""
        message = {
            "type": "price_update",
            "token_id": token_id,
            "price": price,
            "timestamp": datetime.utcnow().isoformat(),
            **(metadata or {})
        }

        disconnected = set()

        # Send to clients subscribed to this token or all prices
        for connection in self.price_connections.copy():
            if connection in self.subscriptions:
                subs = self.subscriptions[connection].get("prices", set())
                if token_id in subs or "*" in subs:  # * means subscribe to all
                    try:
                        await connection.send_json(message)
                        self.total_messages_sent += 1
                    except Exception:
                        disconnected.add(connection)

        # Clean up
        for conn in disconnected:
            self.disconnect(conn)

    async def broadcast_agent_update(self, agent_id: str, status: str, data: dict):
        """Broadcast agent status update to subscribed clients."""
        message = {
            "type": "agent_update",
            "agent_id": agent_id,
            "status": status,
            "data": data,
            "timestamp": datetime.utcnow().isoformat()
        }

        disconnected = set()

        # Send to clients subscribed to this agent
        if agent_id in self.agent_connections:
            for connection in self.agent_connections[agent_id].copy():
                try:
                    await connection.send_json(message)
                    self.total_messages_sent += 1
                except Exception:
                    disconnected.add(connection)

        # Clean up
        for conn in disconnected:
            self.disconnect(conn)

    async def broadcast_agent_thinking(
        self,
        session_id: str,
        agent_type: str,
        thought: str,
        data: Optional[dict] = None
    ):
        """Broadcast agent thinking/reasoning to subscribed clients.

        Args:
            session_id: Session identifier
            agent_type: Type of agent
            thought: Agent's thought/reasoning
            data: Additional data
        """
        message = {
            "type": "agent_thinking",
            "session_id": session_id,
            "agent_type": agent_type,
            "thought": thought,
            "data": data or {},
            "timestamp": datetime.utcnow().isoformat()
        }

        disconnected = set()

        # Send to clients subscribed to this session
        if session_id in self.agent_connections:
            for connection in self.agent_connections[session_id].copy():
                try:
                    await connection.send_json(message)
                    self.total_messages_sent += 1
                except Exception:
                    disconnected.add(connection)

        # Clean up
        for conn in disconnected:
            self.disconnect(conn)

    async def broadcast_agent_decision(
        self,
        session_id: str,
        agent_type: str,
        decision: str,
        data: Optional[dict] = None
    ):
        """Broadcast agent decision to subscribed clients.

        Args:
            session_id: Session identifier
            agent_type: Type of agent
            decision: Agent's decision
            data: Additional data
        """
        message = {
            "type": "agent_decision",
            "session_id": session_id,
            "agent_type": agent_type,
            "decision": decision,
            "data": data or {},
            "timestamp": datetime.utcnow().isoformat()
        }

        disconnected = set()

        # Send to clients subscribed to this session
        if session_id in self.agent_connections:
            for connection in self.agent_connections[session_id].copy():
                try:
                    await connection.send_json(message)
                    self.total_messages_sent += 1
                except Exception:
                    disconnected.add(connection)

        # Clean up
        for conn in disconnected:
            self.disconnect(conn)

    async def broadcast_trade_notification(
        self,
        session_id: str,
        trade_data: dict
    ):
        """Broadcast trade notification to subscribed clients.

        Args:
            session_id: Session identifier
            trade_data: Trade data
        """
        message = {
            "type": "trade_notification",
            "session_id": session_id,
            "trade": trade_data,
            "timestamp": datetime.utcnow().isoformat()
        }

        disconnected = set()

        # Send to clients subscribed to this session
        if session_id in self.agent_connections:
            for connection in self.agent_connections[session_id].copy():
                try:
                    await connection.send_json(message)
                    self.total_messages_sent += 1
                except Exception:
                    disconnected.add(connection)

        # Clean up
        for conn in disconnected:
            self.disconnect(conn)

    async def broadcast_strategy_switch(
        self,
        session_id: str,
        old_strategy: str,
        new_strategy: str,
        reason: str
    ):
        """Broadcast strategy switch notification.

        Args:
            session_id: Session identifier
            old_strategy: Previous strategy
            new_strategy: New strategy
            reason: Reason for switch
        """
        message = {
            "type": "strategy_switch",
            "session_id": session_id,
            "old_strategy": old_strategy,
            "new_strategy": new_strategy,
            "reason": reason,
            "timestamp": datetime.utcnow().isoformat()
        }

        disconnected = set()

        # Send to clients subscribed to this session
        if session_id in self.agent_connections:
            for connection in self.agent_connections[session_id].copy():
                try:
                    await connection.send_json(message)
                    self.total_messages_sent += 1
                except Exception:
                    disconnected.add(connection)

        # Clean up
        for conn in disconnected:
            self.disconnect(conn)

    async def broadcast_market_update(self, market_data: dict):
        """Broadcast market overview update."""
        message = {
            "type": "market_update",
            "data": market_data,
            "timestamp": datetime.utcnow().isoformat()
        }

        disconnected = set()

        for connection in self.market_connections.copy():
            try:
                await connection.send_json(message)
                self.total_messages_sent += 1
            except Exception:
                disconnected.add(connection)

        # Clean up
        for conn in disconnected:
            self.disconnect(conn)

    async def subscribe(self, websocket: WebSocket, subscription_type: str, subscription_id: str):
        """Subscribe a connection to specific updates."""
        if websocket not in self.subscriptions:
            logger.warning("subscription_for_unknown_connection")
            return

        # Add to appropriate subscription set
        if subscription_type == "price":
            self.subscriptions[websocket]["prices"].add(subscription_id)
            self.price_connections.add(websocket)

        elif subscription_type == "agent":
            self.subscriptions[websocket]["agents"].add(subscription_id)
            if subscription_id not in self.agent_connections:
                self.agent_connections[subscription_id] = set()
            self.agent_connections[subscription_id].add(websocket)

        elif subscription_type == "market":
            self.subscriptions[websocket]["markets"].add(subscription_id)
            self.market_connections.add(websocket)

        elif subscription_type == "pair":
            self.subscriptions[websocket]["pairs"].add(subscription_id)

        logger.info(
            "subscription_added",
            type=subscription_type,
            id=subscription_id,
            total_subs=sum(len(s) for s in self.subscriptions[websocket].values())
        )

        # Confirm subscription
        await self.send_personal_message(websocket, {
            "type": "subscription_confirmed",
            "subscription_type": subscription_type,
            "subscription_id": subscription_id,
            "timestamp": datetime.utcnow().isoformat()
        })

    async def unsubscribe(self, websocket: WebSocket, subscription_type: str, subscription_id: str):
        """Unsubscribe a connection from specific updates."""
        if websocket not in self.subscriptions:
            return

        # Remove from subscription set
        if subscription_type == "price":
            self.subscriptions[websocket]["prices"].discard(subscription_id)
            if not self.subscriptions[websocket]["prices"]:
                self.price_connections.discard(websocket)

        elif subscription_type == "agent":
            self.subscriptions[websocket]["agents"].discard(subscription_id)
            if subscription_id in self.agent_connections:
                self.agent_connections[subscription_id].discard(websocket)

        elif subscription_type == "market":
            self.subscriptions[websocket]["markets"].discard(subscription_id)
            if not self.subscriptions[websocket]["markets"]:
                self.market_connections.discard(websocket)

        elif subscription_type == "pair":
            self.subscriptions[websocket]["pairs"].discard(subscription_id)

        logger.info("subscription_removed", type=subscription_type, id=subscription_id)

    async def handle_message(self, websocket: WebSocket, data: dict):
        """Handle incoming WebSocket message."""
        self.total_messages_received += 1

        message_type = data.get("type")

        if message_type == "subscribe":
            await self.subscribe(
                websocket,
                data.get("subscription_type"),
                data.get("subscription_id")
            )

        elif message_type == "unsubscribe":
            await self.unsubscribe(
                websocket,
                data.get("subscription_type"),
                data.get("subscription_id")
            )

        elif message_type == "ping":
            await self.send_personal_message(websocket, {
                "type": "pong",
                "timestamp": datetime.utcnow().isoformat()
            })

        elif message_type == "get_stats":
            await self.send_personal_message(websocket, {
                "type": "stats",
                "data": self.get_stats(),
                "timestamp": datetime.utcnow().isoformat()
            })

        else:
            logger.warning("unknown_message_type", type=message_type)

    def get_stats(self) -> dict:
        """Get connection manager statistics."""
        return {
            "active_connections": len(self.all_connections),
            "price_subscriptions": len(self.price_connections),
            "agent_subscriptions": len(self.agent_connections),
            "market_subscriptions": len(self.market_connections),
            "total_connections_ever": self.total_connections,
            "total_messages_sent": self.total_messages_sent,
            "total_messages_received": self.total_messages_received
        }


# Global connection manager instance
connection_manager = ConnectionManager()
