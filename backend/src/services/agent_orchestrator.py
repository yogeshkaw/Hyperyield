"""Agent Orchestrator.

Coordinates multiple agents, broadcasts status/thinking in real-time,
manages agent lifecycle, and handles strategy switching logic.
"""
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
from enum import Enum
import asyncio
import structlog

from src.agents.state import AgentState
from src.agents.market_analysis import market_analysis_agent
from src.agents.strategy import strategy_agent
from src.agents.risk_management import risk_management_agent
from src.agents.execution import execution_agent
from src.services.agent_status import (
    agent_status_tracker,
    AgentType,
    ActivityType
)

logger = structlog.get_logger()


class AgentPhase(str, Enum):
    """Agent execution phases."""
    MARKET_ANALYSIS = "market_analysis"
    STRATEGY_PLANNING = "strategy_planning"
    RISK_VALIDATION = "risk_validation"
    EXECUTION = "execution"
    COMPLETE = "complete"


class OrchestratorEvent(str, Enum):
    """Orchestrator event types."""
    PHASE_STARTED = "phase_started"
    PHASE_COMPLETED = "phase_completed"
    AGENT_THINKING = "agent_thinking"
    AGENT_DECISION = "agent_decision"
    AGENT_ERROR = "agent_error"
    STRATEGY_SWITCHED = "strategy_switched"
    WORKFLOW_COMPLETE = "workflow_complete"
    WORKFLOW_ERROR = "workflow_error"


class AgentOrchestrator:
    """
    Orchestrates multi-agent trading workflow with real-time visibility.

    Features:
    - Coordinate 4 agents (market analysis, strategy, risk, execution)
    - Broadcast agent status and thinking in real-time
    - Manage agent lifecycle and state
    - Handle strategy switching logic
    - Event emission for WebSocket broadcasting
    - Comprehensive error handling
    """

    def __init__(self):
        """Initialize orchestrator."""
        # Event listeners: event_type -> list of callbacks
        self._event_listeners: Dict[str, List[Callable]] = {}

        # Active workflows: session_id -> workflow state
        self._active_workflows: Dict[str, Dict[str, Any]] = {}

        # Agent execution times
        self._agent_metrics: Dict[str, Dict[str, float]] = {}

    def add_event_listener(
        self,
        event_type: OrchestratorEvent,
        callback: Callable
    ) -> None:
        """Add event listener.

        Args:
            event_type: Type of event to listen for
            callback: Async callback function
        """
        if event_type.value not in self._event_listeners:
            self._event_listeners[event_type.value] = []

        self._event_listeners[event_type.value].append(callback)

        logger.debug(
            "event_listener_added",
            event_type=event_type.value,
            total_listeners=len(self._event_listeners[event_type.value])
        )

    def remove_event_listener(
        self,
        event_type: OrchestratorEvent,
        callback: Callable
    ) -> None:
        """Remove event listener.

        Args:
            event_type: Type of event
            callback: Callback function to remove
        """
        if event_type.value in self._event_listeners:
            try:
                self._event_listeners[event_type.value].remove(callback)
            except ValueError:
                pass

    async def _emit_event(
        self,
        session_id: str,
        event_type: OrchestratorEvent,
        data: Dict[str, Any]
    ) -> None:
        """Emit event to all listeners.

        Args:
            session_id: Session identifier
            event_type: Type of event
            data: Event data
        """
        if event_type.value not in self._event_listeners:
            return

        event_data = {
            "session_id": session_id,
            "event_type": event_type.value,
            "timestamp": datetime.utcnow().isoformat(),
            **data
        }

        # Call all listeners asynchronously
        tasks = []
        for callback in self._event_listeners[event_type.value]:
            try:
                tasks.append(callback(event_data))
            except Exception as e:
                logger.error(
                    "event_listener_error",
                    event_type=event_type.value,
                    error=str(e)
                )

        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    async def execute_workflow(
        self,
        session_id: str,
        user_id: str,
        wallet_address: str,
        permission_id: str,
        permissions: Dict[str, Any],
        strategy: str,
        strategy_params: Dict[str, Any],
        autonomy_level: str = "manual",
        user_preferences: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute multi-agent trading workflow.

        Args:
            session_id: Unique session identifier
            user_id: User identifier
            wallet_address: MultiversX wallet address
            permission_id: Permission ID
            permissions: Permission constraints
            strategy: Trading strategy
            strategy_params: Strategy parameters
            autonomy_level: AI autonomy level (full_auto, semi_auto, manual)
            user_preferences: User preferences for AI

        Returns:
            Workflow result dictionary
        """
        try:
            logger.info(
                "workflow_started",
                session_id=session_id,
                strategy=strategy,
                autonomy=autonomy_level
            )

            # Register session with status tracker
            agent_status_tracker.register_session(
                session_id=session_id,
                user_id=user_id,
                strategy=strategy,
                metadata={
                    "autonomy_level": autonomy_level,
                    "permissions": permissions
                }
            )

            # Create initial state
            state: AgentState = {
                "user_id": user_id,
                "wallet_address": wallet_address,
                "permission_id": permission_id,
                "permissions": permissions,
                "market_analysis": None,
                "price_feeds": {},
                "opportunities": [],
                "strategy": strategy,
                "strategy_params": strategy_params,
                "proposed_trades": [],
                "approved_trades": [],
                "rejected_trades": [],
                "risk_assessment": {},
                "executing_trades": [],
                "executed_trades": [],
                "failed_trades": [],
                "current_agent": "initializing",
                "workflow_status": "running",
                "iteration_count": 0,
                "continuous_mode": False,
                "max_iterations": 1,
                "autonomy_level": autonomy_level,
                "user_preferences": user_preferences or {},
                "strategy_recommendation": None,
                "current_portfolio": None,
                "messages": [],
                "errors": [],
                "vc_validation_errors": [],
                "timestamp": datetime.utcnow()
            }

            # Store workflow state
            self._active_workflows[session_id] = {
                "state": state,
                "started_at": datetime.utcnow(),
                "current_phase": AgentPhase.MARKET_ANALYSIS
            }

            # Execute phases sequentially
            workflow_result = await self._execute_phases(session_id, state)

            # Emit completion event
            await self._emit_event(
                session_id=session_id,
                event_type=OrchestratorEvent.WORKFLOW_COMPLETE,
                data={
                    "executed_trades": len(workflow_result.get("executed_trades", [])),
                    "failed_trades": len(workflow_result.get("failed_trades", [])),
                    "strategy": strategy,
                    "duration_seconds": (
                        datetime.utcnow() - self._active_workflows[session_id]["started_at"]
                    ).total_seconds()
                }
            )

            # Close session
            agent_status_tracker.close_session(session_id)

            # Cleanup
            if session_id in self._active_workflows:
                del self._active_workflows[session_id]

            logger.info(
                "workflow_completed",
                session_id=session_id,
                executed_trades=len(workflow_result.get("executed_trades", []))
            )

            return workflow_result

        except Exception as e:
            logger.error(
                "workflow_error",
                session_id=session_id,
                error=str(e)
            )

            # Emit error event
            await self._emit_event(
                session_id=session_id,
                event_type=OrchestratorEvent.WORKFLOW_ERROR,
                data={"error": str(e)}
            )

            # Close session
            agent_status_tracker.close_session(session_id)

            raise

    async def _execute_phases(
        self,
        session_id: str,
        state: AgentState
    ) -> AgentState:
        """Execute workflow phases sequentially.

        Args:
            session_id: Session identifier
            state: Agent state

        Returns:
            Updated state
        """
        phases = [
            (AgentPhase.MARKET_ANALYSIS, market_analysis_agent, AgentType.MARKET_ANALYSIS),
            (AgentPhase.STRATEGY_PLANNING, strategy_agent, AgentType.STRATEGY),
            (AgentPhase.RISK_VALIDATION, risk_management_agent, AgentType.RISK_MANAGEMENT),
            (AgentPhase.EXECUTION, execution_agent, AgentType.EXECUTION),
        ]

        for phase, agent, agent_type in phases:
            # Update workflow phase
            if session_id in self._active_workflows:
                self._active_workflows[session_id]["current_phase"] = phase

            # Execute phase
            state = await self._execute_phase(
                session_id=session_id,
                phase=phase,
                agent=agent,
                agent_type=agent_type,
                state=state
            )

            # Check if we should skip execution (no approved trades)
            if phase == AgentPhase.RISK_VALIDATION:
                if len(state.get("approved_trades", [])) == 0:
                    logger.info(
                        "skipping_execution",
                        session_id=session_id,
                        reason="no_approved_trades"
                    )
                    break

        return state

    async def _execute_phase(
        self,
        session_id: str,
        phase: AgentPhase,
        agent: Any,
        agent_type: AgentType,
        state: AgentState
    ) -> AgentState:
        """Execute a single workflow phase.

        Args:
            session_id: Session identifier
            phase: Current phase
            agent: Agent instance to execute
            agent_type: Agent type for tracking
            state: Current state

        Returns:
            Updated state
        """
        try:
            # Emit phase start event
            await self._emit_event(
                session_id=session_id,
                event_type=OrchestratorEvent.PHASE_STARTED,
                data={
                    "phase": phase.value,
                    "agent": agent_type.value
                }
            )

            # Log thinking
            agent_status_tracker.log_thinking(
                session_id=session_id,
                agent_type=agent_type,
                thought=f"Starting {phase.value} phase"
            )

            # Update agent status
            agent_status_tracker.update_status(
                session_id=session_id,
                agent_type=agent_type,
                status="working",
                current_task=f"Executing {phase.value}"
            )

            # Emit thinking event
            await self._emit_event(
                session_id=session_id,
                event_type=OrchestratorEvent.AGENT_THINKING,
                data={
                    "agent": agent_type.value,
                    "thought": f"Starting {phase.value} phase"
                }
            )

            # Execute agent with timing
            start_time = datetime.utcnow()

            # Call the appropriate agent method
            if hasattr(agent, 'analyze'):
                state = await agent.analyze(state)
            elif hasattr(agent, 'execute'):
                state = await agent.execute(state)
            elif hasattr(agent, 'validate'):
                state = await agent.validate(state)
            else:
                raise ValueError(f"Agent {agent_type.value} has no execution method")

            execution_time = (datetime.utcnow() - start_time).total_seconds()

            # Update metrics
            if agent_type.value not in self._agent_metrics:
                self._agent_metrics[agent_type.value] = {
                    "total_executions": 0,
                    "total_time": 0.0,
                    "avg_time": 0.0
                }

            metrics = self._agent_metrics[agent_type.value]
            metrics["total_executions"] += 1
            metrics["total_time"] += execution_time
            metrics["avg_time"] = metrics["total_time"] / metrics["total_executions"]

            agent_status_tracker.update_metrics(
                session_id=session_id,
                agent_type=agent_type,
                metrics={
                    "execution_time": execution_time,
                    "total_executions": metrics["total_executions"]
                }
            )

            # Log decision based on phase
            decision_message = self._get_phase_decision(phase, state)
            agent_status_tracker.log_decision(
                session_id=session_id,
                agent_type=agent_type,
                decision=decision_message,
                decision_data={
                    "execution_time": execution_time,
                    "phase": phase.value
                }
            )

            # Emit decision event
            await self._emit_event(
                session_id=session_id,
                event_type=OrchestratorEvent.AGENT_DECISION,
                data={
                    "agent": agent_type.value,
                    "decision": decision_message,
                    "execution_time": execution_time
                }
            )

            # Update agent status to idle
            agent_status_tracker.update_status(
                session_id=session_id,
                agent_type=agent_type,
                status="idle",
                current_task=None
            )

            # Emit phase completion event
            await self._emit_event(
                session_id=session_id,
                event_type=OrchestratorEvent.PHASE_COMPLETED,
                data={
                    "phase": phase.value,
                    "agent": agent_type.value,
                    "execution_time": execution_time
                }
            )

            logger.info(
                "phase_completed",
                session_id=session_id,
                phase=phase.value,
                execution_time=execution_time
            )

            return state

        except Exception as e:
            logger.error(
                "phase_error",
                session_id=session_id,
                phase=phase.value,
                error=str(e)
            )

            # Log error
            agent_status_tracker.log_error(
                session_id=session_id,
                agent_type=agent_type,
                error=str(e),
                error_data={"phase": phase.value}
            )

            # Update status
            agent_status_tracker.update_status(
                session_id=session_id,
                agent_type=agent_type,
                status="error",
                current_task=None
            )

            # Emit error event
            await self._emit_event(
                session_id=session_id,
                event_type=OrchestratorEvent.AGENT_ERROR,
                data={
                    "agent": agent_type.value,
                    "phase": phase.value,
                    "error": str(e)
                }
            )

            # Add error to state
            state["errors"].append({
                "agent": agent_type.value,
                "phase": phase.value,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })

            return state

    def _get_phase_decision(self, phase: AgentPhase, state: AgentState) -> str:
        """Get human-readable decision message for phase.

        Args:
            phase: Workflow phase
            state: Agent state

        Returns:
            Decision message
        """
        if phase == AgentPhase.MARKET_ANALYSIS:
            sentiment = state.get("market_analysis", {}).get("market_sentiment", "unknown")
            opportunities = len(state.get("opportunities", []))
            return f"Market sentiment: {sentiment}, found {opportunities} opportunities"

        elif phase == AgentPhase.STRATEGY_PLANNING:
            proposed = len(state.get("proposed_trades", []))
            return f"Proposed {proposed} trades based on strategy"

        elif phase == AgentPhase.RISK_VALIDATION:
            approved = len(state.get("approved_trades", []))
            rejected = len(state.get("rejected_trades", []))
            return f"Approved {approved} trades, rejected {rejected}"

        elif phase == AgentPhase.EXECUTION:
            executed = len(state.get("executed_trades", []))
            failed = len(state.get("failed_trades", []))
            return f"Executed {executed} trades successfully, {failed} failed"

        return "Phase completed"

    async def switch_strategy(
        self,
        session_id: str,
        new_strategy: str,
        reason: str,
        new_params: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Switch trading strategy for a session.

        Args:
            session_id: Session identifier
            new_strategy: New strategy to switch to
            reason: Reason for switching
            new_params: New strategy parameters

        Returns:
            True if switch successful
        """
        if session_id not in self._active_workflows:
            logger.warning(
                "strategy_switch_failed",
                session_id=session_id,
                reason="session_not_found"
            )
            return False

        workflow = self._active_workflows[session_id]
        state = workflow["state"]
        old_strategy = state["strategy"]

        # Update strategy
        state["strategy"] = new_strategy
        if new_params:
            state["strategy_params"] = new_params

        # Log the switch
        agent_status_tracker.log_activity(
            session_id=session_id,
            agent_type=AgentType.STRATEGY,
            activity_type=ActivityType.INFO,
            message=f"Strategy switched from {old_strategy} to {new_strategy}",
            data={"reason": reason, "new_params": new_params}
        )

        # Emit event
        await self._emit_event(
            session_id=session_id,
            event_type=OrchestratorEvent.STRATEGY_SWITCHED,
            data={
                "old_strategy": old_strategy,
                "new_strategy": new_strategy,
                "reason": reason
            }
        )

        logger.info(
            "strategy_switched",
            session_id=session_id,
            old_strategy=old_strategy,
            new_strategy=new_strategy,
            reason=reason
        )

        return True

    def get_active_sessions(self) -> List[str]:
        """Get list of active session IDs.

        Returns:
            List of session IDs
        """
        return list(self._active_workflows.keys())

    def get_workflow_state(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get workflow state for a session.

        Args:
            session_id: Session identifier

        Returns:
            Workflow state or None
        """
        return self._active_workflows.get(session_id)

    def get_agent_metrics(self) -> Dict[str, Dict[str, float]]:
        """Get global agent performance metrics.

        Returns:
            Agent metrics dictionary
        """
        return self._agent_metrics.copy()


# Global instance
agent_orchestrator = AgentOrchestrator()
