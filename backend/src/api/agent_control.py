"""Agent Control and Monitoring API.

Provides endpoints for agent status, activity tracking, and strategy switching.
"""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from datetime import datetime
import structlog

from src.services.agent_status import (
    agent_status_tracker,
    AgentType,
    ActivityType
)
from src.services.agent_orchestrator import (
    agent_orchestrator,
    OrchestratorEvent
)
from src.services.strategy_switcher import (
    strategy_switcher,
    SwitchTrigger
)
from src.services.websocket_manager import connection_manager

logger = structlog.get_logger()

router = APIRouter()


class StrategySwitchRequest(BaseModel):
    """Strategy switch request."""
    session_id: str = Field(..., description="Agent session ID")
    new_strategy: str = Field(..., description="New strategy to switch to")
    reason: Optional[str] = Field("Manual switch", description="Reason for switching")
    new_params: Optional[Dict[str, Any]] = Field(None, description="New strategy parameters")


class EvaluateStrategySwitchRequest(BaseModel):
    """Evaluate strategy switch request."""
    session_id: str = Field(..., description="Agent session ID")
    current_strategy: str = Field(..., description="Current strategy")
    risk_level: str = Field("medium", description="User risk level: low, medium, high")


@router.get("/sessions/{session_id}/status")
async def get_session_status(session_id: str):
    """Get comprehensive session status.

    Args:
        session_id: Session identifier

    Returns:
        Session status including all agents
    """
    try:
        summary = agent_status_tracker.get_session_summary(session_id)

        if not summary:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session {session_id} not found"
            )

        # Add workflow state if available
        workflow_state = agent_orchestrator.get_workflow_state(session_id)
        if workflow_state:
            summary["workflow"] = {
                "current_phase": workflow_state.get("current_phase"),
                "started_at": workflow_state.get("started_at").isoformat()
                if workflow_state.get("started_at") else None
            }

        return summary

    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_session_status_error", session_id=session_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get session status: {str(e)}"
        )


@router.get("/sessions/{session_id}/activities")
async def get_session_activities(
    session_id: str,
    agent_type: Optional[str] = None,
    activity_type: Optional[str] = None,
    limit: int = 100
):
    """Get session activities with optional filtering.

    Args:
        session_id: Session identifier
        agent_type: Filter by agent type
        activity_type: Filter by activity type
        limit: Maximum activities to return

    Returns:
        List of activities
    """
    try:
        # Convert string to enum if provided
        agent_enum = None
        if agent_type:
            try:
                agent_enum = AgentType(agent_type)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid agent type: {agent_type}"
                )

        activity_enum = None
        if activity_type:
            try:
                activity_enum = ActivityType(activity_type)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid activity type: {activity_type}"
                )

        activities = agent_status_tracker.get_session_activities(
            session_id=session_id,
            agent_type=agent_enum,
            activity_type=activity_enum,
            limit=limit
        )

        return {
            "session_id": session_id,
            "count": len(activities),
            "activities": activities
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_activities_error", session_id=session_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get activities: {str(e)}"
        )


@router.get("/sessions/{session_id}/thinking")
async def get_agent_thinking(session_id: str, limit: int = 10):
    """Get recent agent thinking/reasoning.

    Args:
        session_id: Session identifier
        limit: Maximum thoughts to return

    Returns:
        List of thinking activities
    """
    try:
        thinking = agent_status_tracker.get_recent_thinking(
            session_id=session_id,
            limit=limit
        )

        return {
            "session_id": session_id,
            "count": len(thinking),
            "thoughts": thinking
        }

    except Exception as e:
        logger.error("get_thinking_error", session_id=session_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get thinking: {str(e)}"
        )


@router.get("/sessions/{session_id}/agent/{agent_type}")
async def get_agent_status(session_id: str, agent_type: str):
    """Get status for a specific agent.

    Args:
        session_id: Session identifier
        agent_type: Agent type

    Returns:
        Agent status
    """
    try:
        # Convert string to enum
        try:
            agent_enum = AgentType(agent_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid agent type: {agent_type}"
            )

        status_data = agent_status_tracker.get_agent_status(
            session_id=session_id,
            agent_type=agent_enum
        )

        if not status_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Agent {agent_type} not found in session {session_id}"
            )

        return status_data

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "get_agent_status_error",
            session_id=session_id,
            agent_type=agent_type,
            error=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get agent status: {str(e)}"
        )


@router.post("/sessions/{session_id}/strategy/switch")
async def switch_strategy(session_id: str, request: StrategySwitchRequest):
    """Manually switch trading strategy.

    Args:
        session_id: Session identifier
        request: Strategy switch request

    Returns:
        Switch confirmation
    """
    try:
        success = await agent_orchestrator.switch_strategy(
            session_id=session_id,
            new_strategy=request.new_strategy,
            reason=request.reason or "Manual switch",
            new_params=request.new_params
        )

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session {session_id} not found or not active"
            )

        # Record the switch
        strategy_switcher.record_switch(
            session_id=session_id,
            old_strategy="unknown",  # Would fetch from session state
            new_strategy=request.new_strategy,
            trigger=SwitchTrigger.USER_PREFERENCE,
            reasoning=[request.reason or "Manual switch"]
        )

        # Broadcast strategy switch
        await connection_manager.broadcast_strategy_switch(
            session_id=session_id,
            old_strategy="previous",  # Would fetch from session state
            new_strategy=request.new_strategy,
            reason=request.reason or "Manual switch"
        )

        logger.info(
            "strategy_switched",
            session_id=session_id,
            new_strategy=request.new_strategy
        )

        return {
            "success": True,
            "session_id": session_id,
            "new_strategy": request.new_strategy,
            "reason": request.reason,
            "timestamp": datetime.utcnow().isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "switch_strategy_error",
            session_id=session_id,
            error=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to switch strategy: {str(e)}"
        )


@router.post("/sessions/{session_id}/strategy/evaluate")
async def evaluate_strategy_switch(
    session_id: str,
    request: EvaluateStrategySwitchRequest
):
    """Evaluate if strategy should be switched based on market conditions.

    Args:
        session_id: Session identifier
        request: Evaluation request

    Returns:
        Strategy switch evaluation
    """
    try:
        decision = await strategy_switcher.evaluate_strategy_switch(
            session_id=session_id,
            current_strategy=request.current_strategy,
            risk_level=request.risk_level
        )

        return decision.to_dict()

    except Exception as e:
        logger.error(
            "evaluate_switch_error",
            session_id=session_id,
            error=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to evaluate strategy switch: {str(e)}"
        )


@router.get("/sessions/{session_id}/strategy/history")
async def get_strategy_switch_history(session_id: str):
    """Get strategy switch history for a session.

    Args:
        session_id: Session identifier

    Returns:
        List of strategy switches
    """
    try:
        history = strategy_switcher.get_switch_history(session_id)

        return {
            "session_id": session_id,
            "total_switches": len(history),
            "history": history
        }

    except Exception as e:
        logger.error(
            "get_switch_history_error",
            session_id=session_id,
            error=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get switch history: {str(e)}"
        )


@router.get("/sessions/active")
async def get_active_sessions():
    """Get all active agent sessions.

    Returns:
        List of active session IDs
    """
    try:
        active_sessions = agent_orchestrator.get_active_sessions()

        # Get summary for each session
        sessions_data = []
        for session_id in active_sessions:
            summary = agent_status_tracker.get_session_summary(session_id)
            if summary:
                sessions_data.append(summary)

        return {
            "count": len(sessions_data),
            "sessions": sessions_data
        }

    except Exception as e:
        logger.error("get_active_sessions_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get active sessions: {str(e)}"
        )


@router.get("/metrics/agents")
async def get_agent_metrics():
    """Get global agent performance metrics.

    Returns:
        Agent metrics
    """
    try:
        metrics = agent_orchestrator.get_agent_metrics()
        global_stats = agent_status_tracker.get_global_stats()

        return {
            "agent_metrics": metrics,
            "global_stats": global_stats,
            "timestamp": datetime.utcnow().isoformat()
        }

    except Exception as e:
        logger.error("get_agent_metrics_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get agent metrics: {str(e)}"
        )


@router.post("/sessions/{session_id}/record-trade")
async def record_trade_performance(
    session_id: str,
    strategy: str,
    pnl: float,
    volume: float
):
    """Record trade for performance tracking.

    Args:
        session_id: Session identifier
        strategy: Strategy name
        pnl: Trade PnL
        volume: Trade volume

    Returns:
        Confirmation
    """
    try:
        strategy_switcher.record_trade(
            session_id=session_id,
            strategy=strategy,
            pnl=pnl,
            volume=volume
        )

        return {
            "success": True,
            "session_id": session_id,
            "message": "Trade performance recorded",
            "timestamp": datetime.utcnow().isoformat()
        }

    except Exception as e:
        logger.error("record_trade_error", session_id=session_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to record trade: {str(e)}"
        )
