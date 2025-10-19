"""Monitoring API endpoints.

Endpoints for starting, stopping, and monitoring real-time trading sessions.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
from datetime import datetime
import structlog

from src.services.background_tasks import background_task_manager
from src.services.realtime_monitor import realtime_monitor

logger = structlog.get_logger()

router = APIRouter(prefix="/api/monitoring", tags=["monitoring"])


class StartMonitoringRequest(BaseModel):
    """Request to start monitoring session."""
    user_id: str = Field(..., description="User ID")
    wallet_address: str = Field(..., description="MultiversX wallet address")
    permission_id: str = Field(..., description="Permission/VC ID")
    permissions: Dict[str, Any] = Field(..., description="Permission constraints")

    # SIMPLIFIED: User only sets risk level
    risk_level: str = Field(
        default="medium",
        description="Risk tolerance: low (conservative), medium (balanced), high (aggressive)"
    )

    # Optional: Additional preferences
    max_trade_size: Optional[float] = Field(
        None,
        description="Override max trade size (within VC limits)"
    )

    use_realtime_monitor: bool = Field(
        default=True,
        description="Use realtime monitor (6s intervals) vs continuous workflow"
    )


class StopMonitoringRequest(BaseModel):
    """Request to stop monitoring session."""
    session_id: str = Field(..., description="Session ID to stop")


@router.post("/start")
async def start_monitoring(request: StartMonitoringRequest) -> Dict[str, Any]:
    """
    Start AI-powered monitoring - User sets ONLY risk level, AI does the rest.

    ## How It Works:
    1. **User Input**: Risk level (low/medium/high)
    2. **AI Analyzes**: Market conditions, volatility, liquidity, patterns
    3. **AI Selects**: Best strategy within risk constraints
    4. **AI Executes**: Trades based on strategy + market analysis

    ## Risk Levels:
    - **LOW**: Conservative (DCA, established yield farms)
    - **MEDIUM**: Balanced (Grid, moderate yields, selective arbitrage)
    - **HIGH**: Aggressive (Arbitrage, high-APY farms, frequent trades)

    ## Real-time Updates:
    Connect to WebSocket at `/ws/monitoring/{session_id}` to see:
    - AI thought process
    - Strategy selection reasoning
    - Trade execution status
    - Market analysis updates

    Returns:
        Session with AI decision and thought process
    """
    try:
        # Validate risk level
        risk_level = request.risk_level.lower()
        if risk_level not in ["low", "medium", "high"]:
            raise HTTPException(
                status_code=400,
                detail="risk_level must be: low, medium, or high"
            )

        logger.info("Starting AI-powered monitoring", risk_level=risk_level, user=request.user_id)

        # Get current market conditions
        from src.services.market_monitor import market_monitor
        from src.agents.risk_based_strategy_selector import risk_based_strategy_selector
        from src.api.websocket import stream_ai_thinking, stream_strategy_selected

        market_pulse = await market_monitor.get_market_pulse()

        market_analysis = {
            "volatility_index": market_pulse.get("volatility_index", 15),
            "market_state": market_pulse.get("market_state", "unknown"),
            "market_sentiment": market_pulse.get("market_sentiment", "unknown"),
            "total_tvl_usd": market_pulse.get("total_tvl_usd", 0),
            "total_volume_24h": market_pulse.get("total_volume_24h_usd", 0)
        }

        # AI selects strategy based on risk level + market
        ai_decision = risk_based_strategy_selector.select_strategy(
            risk_level=risk_level,
            market_analysis=market_analysis
        )

        logger.info(
            "AI strategy selected",
            strategy=ai_decision["selected_strategy"],
            confidence=ai_decision["confidence"],
            risk_level=risk_level
        )

        # Generate session ID
        session_id = f"{request.user_id}_{int(datetime.utcnow().timestamp())}"

        # Get risk-adjusted parameters
        strategy_params = risk_based_strategy_selector.get_risk_adjusted_params(
            strategy=ai_decision["selected_strategy"],
            risk_level=risk_level,
            base_params={}
        )

        # Override max trade size if provided
        if request.max_trade_size:
            vc_max = request.permissions.get("max_trade_size", float("inf"))
            strategy_params["max_trade_size"] = min(request.max_trade_size, vc_max)

        # Start monitoring
        result = await background_task_manager.start_monitoring_session(
            session_id=session_id,
            user_id=request.user_id,
            wallet_address=request.wallet_address,
            permission_id=request.permission_id,
            permissions=request.permissions,
            strategy=ai_decision["selected_strategy"],
            strategy_params=strategy_params,
            use_realtime_monitor=request.use_realtime_monitor
        )

        if result["status"] == "error":
            raise HTTPException(status_code=400, detail=result["message"])

        # Stream AI decision to WebSocket (if connected)
        await stream_ai_thinking(session_id, ai_decision["thought_process"])
        await stream_strategy_selected(session_id, ai_decision)

        # Build response
        response = {
            "status": "success",
            "session_id": session_id,
            "risk_level": risk_level,
            "message": f"AI-powered monitoring started in {'realtime' if request.use_realtime_monitor else 'continuous'} mode",
            "ai_decision": {
                "selected_strategy": ai_decision["selected_strategy"],
                "confidence": ai_decision["confidence"],
                "reasoning": ai_decision["reasoning"],
                "thought_process": ai_decision["thought_process"],
                "market_snapshot": ai_decision["market_snapshot"],
                "risk_constraints": ai_decision["risk_constraints"],
                "alternative_strategies": ai_decision.get("alternative_strategies", [])
            },
            "websocket_url": f"ws://localhost:8000/ws/monitoring/{session_id}",
            "next_steps": [
                f"Connect to WebSocket to see real-time updates",
                f"AI will continuously monitor and trade within {risk_level} risk constraints",
                f"Stop anytime with POST /api/monitoring/stop"
            ]
        }

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Start monitoring failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stop")
async def stop_monitoring(request: StopMonitoringRequest) -> Dict[str, Any]:
    """
    Stop an active monitoring session.

    Returns:
        Session statistics
    """
    try:
        result = await background_task_manager.stop_monitoring_session(
            session_id=request.session_id
        )

        if result["status"] == "error":
            raise HTTPException(status_code=404, detail=result["message"])

        return {
            "status": "success",
            "message": "Monitoring stopped",
            "session": result["session"],
            "stats": result["stats"]
        }

    except Exception as e:
        logger.error("Stop monitoring failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{session_id}")
async def get_session_status(session_id: str) -> Dict[str, Any]:
    """
    Get status of a monitoring session.

    Returns:
        Session information
    """
    try:
        session = background_task_manager.get_session_status(session_id)

        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        return {
            "status": "success",
            "session": session
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Get session status failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions")
async def get_all_sessions() -> Dict[str, Any]:
    """
    Get all active monitoring sessions.

    Returns:
        List of active sessions
    """
    try:
        sessions = background_task_manager.get_all_sessions()

        return {
            "status": "success",
            "count": len(sessions),
            "sessions": sessions
        }

    except Exception as e:
        logger.error("Get sessions failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_monitoring_stats() -> Dict[str, Any]:
    """
    Get overall monitoring statistics.

    Returns:
        Monitoring stats including realtime monitor performance
    """
    try:
        stats = background_task_manager.get_monitoring_stats()

        return {
            "status": "success",
            "stats": stats
        }

    except Exception as e:
        logger.error("Get monitoring stats failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def monitoring_health() -> Dict[str, Any]:
    """
    Health check for monitoring system.

    Returns:
        Health status
    """
    try:
        stats = background_task_manager.get_monitoring_stats()

        return {
            "status": "healthy",
            "active_sessions": stats["active_sessions"],
            "realtime_monitor_running": realtime_monitor.is_running,
            "timestamp": datetime.utcnow().isoformat()
        }

    except Exception as e:
        logger.error("Health check failed", error=str(e))
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }
