"""AI Agent management API endpoints."""
from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from typing import Optional, List, Dict
import structlog

from src.services.agent_service import agent_service, StrategyType
from src.agents.risk_based_strategy_selector import risk_based_strategy_selector
from src.agents.market_analysis import market_analysis_agent

logger = structlog.get_logger()

router = APIRouter()


class CreateAgentRequest(BaseModel):
    """Request model for creating an agent."""
    credential_id: str
    agent_purpose: str
    strategy: str  # dca, grid, arbitrage, yield_optimizer
    config: Dict


class CreateRiskBasedAgentRequest(BaseModel):
    """Request model for creating a risk-based agent."""
    credential_id: str
    agent_purpose: str
    risk_level: str  # low, medium, high
    config: Optional[Dict] = {}


class AgentControlRequest(BaseModel):
    """Request model for agent control (start/stop/pause)."""
    credential_id: str


@router.post("/create")
async def create_agent(request: CreateAgentRequest):
    """
    Create a new AI trading agent.

    Args:
        credential_id: Unique credential/wallet identifier
        agent_purpose: Description of agent's purpose
        strategy: Trading strategy (dca, grid, arbitrage, yield_optimizer)
        config: Strategy-specific configuration
    """
    try:
        # Validate strategy type
        try:
            strategy = StrategyType(request.strategy)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid strategy: {request.strategy}"
            )

        agent = await agent_service.create_agent(
            credential_id=request.credential_id,
            agent_purpose=request.agent_purpose,
            strategy=strategy,
            config=request.config
        )

        return agent

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to create agent", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/create-risk-based")
async def create_risk_based_agent(request: CreateRiskBasedAgentRequest):
    """
    Create a new AI trading agent based on risk level.

    The AI will:
    1. Analyze current market conditions
    2. Select optimal strategy based on risk level + market analysis
    3. Create and configure the agent with AI-selected strategy

    Args:
        credential_id: Unique credential/wallet identifier
        agent_purpose: Description of agent's purpose
        risk_level: Risk tolerance (low, medium, high)
        config: Optional configuration overrides
    """
    try:
        # Validate risk level
        risk_level = request.risk_level.lower()
        if risk_level not in ["low", "medium", "high"]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid risk level: {request.risk_level}. Must be low, medium, or high."
            )

        logger.info("AI analyzing market for risk-based agent creation", risk_level=risk_level)

        # Step 1: Get market analysis
        from src.agents.state import AgentState
        temp_state: AgentState = {
            "user_id": "temp",
            "wallet_address": "temp",
            "permission_id": "temp",
            "permissions": {},
            "market_analysis": None,
            "price_feeds": {},
            "opportunities": [],
            "strategy": "temp",
            "strategy_params": {},
            "proposed_trades": [],
            "approved_trades": [],
            "rejected_trades": [],
            "risk_assessment": {},
            "executing_trades": [],
            "executed_trades": [],
            "failed_trades": [],
            "current_agent": "market_analyzer",
            "workflow_status": "running",
            "iteration_count": 0,
            "continuous_mode": False,
            "max_iterations": 1,
            "messages": [],
            "errors": [],
            "timestamp": None,
            "vc_validation_errors": []
        }

        market_state = await market_analysis_agent.analyze(temp_state)
        market_analysis = market_state.get("market_analysis", {})

        logger.info("Market analysis complete",
                   volatility=market_analysis.get("volatility_index"),
                   market_state=market_analysis.get("market_state"))

        # Step 2: AI selects optimal strategy
        strategy_decision = risk_based_strategy_selector.select_strategy(
            risk_level=risk_level,
            market_analysis=market_analysis,
            current_portfolio=None
        )

        selected_strategy = strategy_decision["selected_strategy"]
        ai_confidence = strategy_decision["confidence"]
        ai_reasoning = strategy_decision["reasoning"]
        thought_process = strategy_decision["thought_process"]

        logger.info("AI selected strategy",
                   strategy=selected_strategy,
                   confidence=ai_confidence,
                   risk_level=risk_level)

        # Step 3: Get risk-adjusted parameters
        base_config = request.config or {}
        adjusted_config = risk_based_strategy_selector.get_risk_adjusted_params(
            strategy=selected_strategy,
            risk_level=risk_level,
            base_params=base_config
        )

        # Step 4: Create agent with AI-selected strategy
        try:
            strategy_type = StrategyType(selected_strategy)
        except ValueError:
            raise HTTPException(
                status_code=500,
                detail=f"AI selected invalid strategy: {selected_strategy}"
            )

        agent = await agent_service.create_agent(
            credential_id=request.credential_id,
            agent_purpose=f"{request.agent_purpose} (AI-Selected: {selected_strategy.upper()})",
            strategy=strategy_type,
            config=adjusted_config
        )

        # Add AI decision context to response
        return {
            **agent,
            "ai_decision": {
                "selected_strategy": selected_strategy,
                "confidence": ai_confidence,
                "risk_level": risk_level,
                "reasoning": ai_reasoning,
                "thought_process": thought_process,
                "market_snapshot": strategy_decision.get("market_snapshot"),
                "risk_constraints": strategy_decision.get("risk_constraints"),
                "alternative_strategies": strategy_decision.get("alternative_strategies", [])
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to create risk-based agent", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/start")
async def start_agent(request: AgentControlRequest):
    """
    Start an AI trading agent.

    The agent will begin executing trades based on its configured strategy.
    """
    try:
        agent = await agent_service.start_agent(request.credential_id)

        if not agent:
            raise HTTPException(status_code=404, detail="Agent not found")

        return {
            "success": True,
            "message": "Agent started",
            "agent": agent
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to start agent", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pause")
async def pause_agent(request: AgentControlRequest):
    """Pause an AI trading agent."""
    try:
        agent = await agent_service.pause_agent(request.credential_id)

        if not agent:
            raise HTTPException(status_code=404, detail="Agent not found")

        return {
            "success": True,
            "message": "Agent paused",
            "agent": agent
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to pause agent", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stop")
async def stop_agent(request: AgentControlRequest):
    """Stop an AI trading agent."""
    try:
        agent = await agent_service.stop_agent(request.credential_id)

        if not agent:
            raise HTTPException(status_code=404, detail="Agent not found")

        return {
            "success": True,
            "message": "Agent stopped",
            "agent": agent
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to stop agent", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{credential_id}")
async def get_agent_status(credential_id: str):
    """
    Get agent status and statistics.

    Returns current status, performance metrics, and active position.
    """
    try:
        agent = await agent_service.get_agent(credential_id)

        if not agent:
            raise HTTPException(status_code=404, detail="Agent not found")

        return agent

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to fetch agent status", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list")
async def list_agents():
    """
    List all AI trading agents.

    Returns all agents across all credentials.
    """
    try:
        agents = await agent_service.get_all_agents()

        return {
            "count": len(agents),
            "agents": agents
        }

    except Exception as e:
        logger.error("Failed to list agents", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{credential_id}")
async def get_agent_history(
    credential_id: str,
    limit: int = 100
):
    """
    Get agent trade history.

    Returns the list of trades executed by the agent.
    """
    try:
        history = await agent_service.get_agent_history(
            credential_id=credential_id,
            limit=limit
        )

        return {
            "credential_id": credential_id,
            "count": len(history),
            "trades": history
        }

    except Exception as e:
        logger.error("Failed to fetch agent history", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/strategies")
async def get_available_strategies():
    """
    Get available trading strategies.

    Returns list of all available AI agent strategies with their configurations.
    """
    try:
        strategies = await agent_service.get_available_strategies()

        return {
            "count": len(strategies),
            "strategies": strategies
        }

    except Exception as e:
        logger.error("Failed to fetch strategies", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/workflow/{credential_id}")
async def get_agent_workflow_state(credential_id: str):
    """
    Get detailed LangGraph workflow state for an agent.

    Returns the complete workflow state including:
    - Market analysis results
    - Proposed trades from strategy agent
    - Risk assessment from risk management agent
    - Executed/failed trades from execution agent
    - Inter-agent messages
    - Errors and warnings
    """
    try:
        workflow_state = await agent_service.get_agent_workflow_state(credential_id)

        if not workflow_state:
            raise HTTPException(
                status_code=404,
                detail="Agent not found or no workflow state available"
            )

        # Return detailed workflow information
        return {
            "credential_id": credential_id,
            "workflow_status": workflow_state.get("workflow_status"),
            "current_agent": workflow_state.get("current_agent"),
            "market_analysis": workflow_state.get("market_analysis"),
            "opportunities": workflow_state.get("opportunities", []),
            "proposed_trades": workflow_state.get("proposed_trades", []),
            "approved_trades": workflow_state.get("approved_trades", []),
            "rejected_trades": workflow_state.get("rejected_trades", []),
            "executed_trades": workflow_state.get("executed_trades", []),
            "failed_trades": workflow_state.get("failed_trades", []),
            "risk_assessment": workflow_state.get("risk_assessment", {}),
            "messages": workflow_state.get("messages", []),
            "errors": workflow_state.get("errors", []),
            "timestamp": workflow_state.get("timestamp")
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to fetch workflow state", credential_id=credential_id, error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
