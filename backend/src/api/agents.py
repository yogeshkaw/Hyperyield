"""Agent API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from pydantic import BaseModel
from typing import Dict, Any, Optional
from datetime import datetime, timezone
import uuid
import structlog
import asyncio

from src.services.database import get_db, AsyncSessionLocal
from src.models.session import AgentSession
from src.models.permission import Permission
from src.agents.workflow import run_agent_workflow as execute_agent_workflow

logger = structlog.get_logger()

router = APIRouter()

# In-memory storage for running agents (in production, use Redis)
running_agents: Dict[str, Any] = {}


class StartAgentRequest(BaseModel):
    """Request to start an agent."""
    user_id: str
    permission_id: str
    strategy: str = "dca"  # dca, arbitrage, yield_optimizer
    strategy_params: Dict[str, Any] = {
        "interval_minutes": 60,
        "amount_per_trade": 100,
        "token_pair": "EGLD/USDC"
    }


class AgentStatusResponse(BaseModel):
    """Agent status response."""
    session_id: str
    user_id: str
    agent_id: str
    strategy: str
    status: str
    started_at: datetime
    stopped_at: Optional[datetime]
    last_activity_at: Optional[datetime]
    trades_executed: int
    trades_success: int
    trades_failed: int
    total_volume: float
    total_pnl: float
    avg_execution_time: float
    last_error: Optional[str]


class StartAgentResponse(BaseModel):
    """Start agent response."""
    session_id: str
    message: str
    status: str


async def run_agent_workflow_background(
    session_id: str,
    user_id: str,
    permission_id: str,
    wallet_address: str,
    strategy: str,
    strategy_params: Dict[str, Any],
    permissions: Dict[str, Any]
):
    """
    Run LangGraph agent workflow in background.

    This creates its own database session to avoid issues with FastAPI's
    request-scoped sessions.
    """
    try:
        logger.info("Starting agent workflow background task",
                   session_id=session_id,
                   strategy=strategy)

        # Run workflow loop
        iteration = 0
        max_iterations = 100  # Safety limit

        while session_id in running_agents and iteration < max_iterations:
            try:
                logger.info("Agent iteration", session_id=session_id, iteration=iteration)

                # Execute the real LangGraph workflow with 4 agents
                workflow_result = await execute_agent_workflow(
                    user_id=user_id,
                    wallet_address=wallet_address,
                    permission_id=permission_id,
                    permissions=permissions,
                    strategy=strategy,
                    strategy_params=strategy_params
                )

                # Create new database session for updates
                async with AsyncSessionLocal() as db:
                    try:
                        # Update session metrics
                        result = await db.execute(
                            select(AgentSession).where(AgentSession.id == uuid.UUID(session_id))
                        )
                        session = result.scalar_one_or_none()

                        if session:
                            executed_trades = workflow_result.get("executed_trades", [])
                            failed_trades = workflow_result.get("failed_trades", [])

                            session.last_activity_at = datetime.utcnow()
                            session.trades_executed = (session.trades_executed or 0) + len(executed_trades)
                            session.trades_success = (session.trades_success or 0) + len([
                                t for t in executed_trades if t.get("status") == "success"
                            ])
                            session.trades_failed = (session.trades_failed or 0) + len(failed_trades)

                            # Calculate total volume and PnL
                            for trade in executed_trades:
                                amount = trade.get("amount", 0)
                                session.total_volume = (session.total_volume or 0) + amount

                                # Simple PnL calculation
                                if trade.get("status") == "success":
                                    expected = trade.get("expected_output", 0)
                                    actual = trade.get("actual_output", expected)
                                    pnl = (actual - expected) * amount * 0.01
                                    session.total_pnl = (session.total_pnl or 0) + pnl

                            await db.commit()

                            logger.info("Session updated",
                                       session_id=session_id,
                                       trades_executed=session.trades_executed,
                                       total_pnl=session.total_pnl)

                    except Exception as e:
                        logger.error("Failed to update session", error=str(e))
                        await db.rollback()

                # Wait for next iteration based on strategy
                interval = strategy_params.get("interval_minutes", 60) * 60
                await asyncio.sleep(min(interval, 300))  # Cap at 5 minutes for demo

                iteration += 1

            except Exception as e:
                logger.error("Agent iteration error", session_id=session_id, error=str(e))

                # Update session with error
                async with AsyncSessionLocal() as db:
                    try:
                        result = await db.execute(
                            select(AgentSession).where(AgentSession.id == uuid.UUID(session_id))
                        )
                        session = result.scalar_one_or_none()
                        if session:
                            session.last_error = str(e)
                            session.error_count = (session.error_count or 0) + 1
                            await db.commit()
                    except Exception as db_error:
                        logger.error("Failed to update error in session", error=str(db_error))

                await asyncio.sleep(60)  # Wait 1 minute before retry

        logger.info("Agent workflow completed", session_id=session_id, iterations=iteration)

    except Exception as e:
        logger.error("Agent workflow fatal error", session_id=session_id, error=str(e))
    finally:
        # Cleanup
        if session_id in running_agents:
            del running_agents[session_id]
            logger.info("Agent removed from running agents", session_id=session_id)


@router.post("/start", response_model=StartAgentResponse, status_code=status.HTTP_201_CREATED)
async def start_agent(
    request: StartAgentRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """Start agent with strategy."""
    try:
        # Validate permission
        result = await db.execute(
            select(Permission).where(
                and_(
                    Permission.id == uuid.UUID(request.permission_id),
                    Permission.user_id == uuid.UUID(request.user_id),
                    Permission.revoked == False
                )
            )
        )
        permission = result.scalar_one_or_none()

        if not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Permission not found or revoked"
            )

        # Check if permission expired
        if permission.expires_at < datetime.now(timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Permission has expired"
            )

        # Check if agent already running with this permission
        existing_session = await db.execute(
            select(AgentSession).where(
                and_(
                    AgentSession.permission_id == uuid.UUID(request.permission_id),
                    AgentSession.status == "running"
                )
            )
        )
        if existing_session.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Agent already running with this permission"
            )

        # Create agent session
        session = AgentSession(
            id=uuid.uuid4(),
            user_id=uuid.UUID(request.user_id),
            agent_id=permission.agent_id,
            permission_id=permission.id,
            strategy=request.strategy,
            strategy_params=request.strategy_params,
            status="running",
            trades_executed=0,
            trades_success=0,
            trades_failed=0,
            error_count=0
        )

        db.add(session)
        await db.commit()
        await db.refresh(session)

        session_id = str(session.id)

        # Store in running agents
        running_agents[session_id] = {
            "session": session,
            "permission": permission,
            "started_at": datetime.utcnow()
        }

        # Prepare permissions dict from Permission model
        permissions_dict = {
            "max_trade_size": float(permission.max_transaction_value or 1000),
            "allowed_protocols": ["xExchange", "JewelSwap", "Autoscale"],
            "max_slippage": 0.5,
            "allowed_tokens": permission.allowed_tokens or [
                "EGLD-000000", "USDC-c76f1f", "MEX-455c57"
            ]
        }

        # Start workflow in background using asyncio.create_task
        # This allows the workflow to run independently without blocking the API response
        asyncio.create_task(
            run_agent_workflow_background(
                session_id=session_id,
                user_id=request.user_id,
                permission_id=request.permission_id,
                wallet_address=permission.wallet_address,
                strategy=request.strategy,
                strategy_params=request.strategy_params,
                permissions=permissions_dict
            )
        )

        logger.info(
            "agent_started",
            user_id=request.user_id,
            session_id=session_id,
            strategy=request.strategy
        )

        return StartAgentResponse(
            session_id=session_id,
            message="Agent started successfully",
            status="running"
        )

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error("start_agent_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start agent: {str(e)}"
        )


@router.post("/stop/{session_id}", status_code=status.HTTP_200_OK)
async def stop_agent(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Stop running agent."""
    try:
        # Find session
        result = await db.execute(
            select(AgentSession).where(AgentSession.id == uuid.UUID(session_id))
        )
        session = result.scalar_one_or_none()

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Agent session not found"
            )

        if session.status != "running":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Agent is not running (status: {session.status})"
            )

        # Stop agent
        session.status = "stopped"
        session.stopped_at = datetime.utcnow()

        await db.commit()

        # Remove from running agents
        if session_id in running_agents:
            del running_agents[session_id]

        logger.info(
            "agent_stopped",
            session_id=session_id
        )

        return {
            "message": "Agent stopped successfully",
            "session_id": session_id,
            "stopped_at": session.stopped_at.isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error("stop_agent_error", error=str(e), session_id=session_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to stop agent: {str(e)}"
        )


@router.get("/status/{session_id}", response_model=AgentStatusResponse)
async def get_agent_status(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get agent status."""
    try:
        # Find session
        result = await db.execute(
            select(AgentSession).where(AgentSession.id == uuid.UUID(session_id))
        )
        session = result.scalar_one_or_none()

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Agent session not found"
            )

        return AgentStatusResponse(
            session_id=str(session.id),
            user_id=str(session.user_id),
            agent_id=str(session.agent_id),
            strategy=session.strategy,
            status=session.status,
            started_at=session.started_at,
            stopped_at=session.stopped_at,
            last_activity_at=session.last_activity_at,
            trades_executed=session.trades_executed or 0,
            trades_success=session.trades_success or 0,
            trades_failed=session.trades_failed or 0,
            total_volume=float(session.total_volume or 0),
            total_pnl=float(session.total_pnl or 0),
            avg_execution_time=float(session.avg_execution_time or 0),
            last_error=session.last_error
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_agent_status_error", error=str(e), session_id=session_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get agent status: {str(e)}"
        )


@router.get("/sessions", response_model=list[AgentStatusResponse])
async def get_user_sessions(
    user_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    status_filter: Optional[str] = None
):
    """Get all agent sessions."""
    try:
        query = select(AgentSession)

        if user_id:
            query = query.where(AgentSession.user_id == uuid.UUID(user_id))

        if status_filter:
            query = query.where(AgentSession.status == status_filter)

        query = query.order_by(AgentSession.started_at.desc())

        result = await db.execute(query)
        sessions = result.scalars().all()

        return [
            AgentStatusResponse(
                session_id=str(s.id),
                user_id=str(s.user_id),
                agent_id=str(s.agent_id),
                strategy=s.strategy,
                status=s.status,
                started_at=s.started_at,
                stopped_at=s.stopped_at,
                last_activity_at=s.last_activity_at,
                trades_executed=s.trades_executed or 0,
                trades_success=s.trades_success or 0,
                trades_failed=s.trades_failed or 0,
                total_volume=float(s.total_volume or 0),
                total_pnl=float(s.total_pnl or 0),
                avg_execution_time=float(s.avg_execution_time or 0),
                last_error=s.last_error
            )
            for s in sessions
        ]

    except Exception as e:
        logger.error("get_user_sessions_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch sessions"
        )
