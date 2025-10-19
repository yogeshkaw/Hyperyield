"""Background Task Manager for Continuous Monitoring.

Manages long-running background tasks including real-time market monitoring,
workflow execution, and session management.
"""
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime
import structlog

from src.services.realtime_monitor import realtime_monitor
from src.agents.workflow import run_agent_workflow

logger = structlog.get_logger()


class BackgroundTaskManager:
    """
    Manages background tasks for continuous operation.

    Features:
    - Session management (start/stop monitoring)
    - Multiple concurrent monitoring sessions
    - Task lifecycle management
    - Status tracking and statistics
    """

    def __init__(self):
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        self.tasks: Dict[str, asyncio.Task] = {}

    async def start_monitoring_session(
        self,
        session_id: str,
        user_id: str,
        wallet_address: str,
        permission_id: str,
        permissions: Dict[str, Any],
        strategy: str,
        strategy_params: Dict[str, Any],
        use_realtime_monitor: bool = True
    ) -> Dict[str, Any]:
        """
        Start a new monitoring session.

        Args:
            session_id: Unique session identifier
            user_id: User ID
            wallet_address: MultiversX wallet address
            permission_id: Permission/VC ID
            permissions: Permission constraints
            strategy: Trading strategy
            strategy_params: Strategy parameters
            use_realtime_monitor: If True, uses realtime monitor (6s intervals).
                                 If False, uses continuous workflow mode.

        Returns:
            Session info
        """
        if session_id in self.active_sessions:
            logger.warning("Session already active", session_id=session_id)
            return {
                "status": "error",
                "message": "Session already active"
            }

        logger.info(
            "Starting monitoring session",
            session_id=session_id,
            user_id=user_id,
            strategy=strategy,
            mode="realtime" if use_realtime_monitor else "continuous_workflow"
        )

        # Create session record
        session = {
            "session_id": session_id,
            "user_id": user_id,
            "wallet_address": wallet_address,
            "permission_id": permission_id,
            "permissions": permissions,
            "strategy": strategy,
            "strategy_params": strategy_params,
            "use_realtime_monitor": use_realtime_monitor,
            "started_at": datetime.utcnow(),
            "status": "running"
        }

        self.active_sessions[session_id] = session

        if use_realtime_monitor:
            # Use realtime monitor (6-second intervals)
            await realtime_monitor.start_monitoring(
                user_id=user_id,
                permission_id=permission_id,
                permissions=permissions,
                strategy=strategy,
                strategy_params=strategy_params,
                workflow_callback=self._workflow_callback
            )
        else:
            # Use continuous workflow mode
            task = asyncio.create_task(
                self._run_continuous_workflow(
                    session_id=session_id,
                    user_id=user_id,
                    wallet_address=wallet_address,
                    permission_id=permission_id,
                    permissions=permissions,
                    strategy=strategy,
                    strategy_params=strategy_params
                )
            )

            self.tasks[session_id] = task

        return {
            "status": "success",
            "session": session
        }

    async def stop_monitoring_session(self, session_id: str) -> Dict[str, Any]:
        """
        Stop a monitoring session.

        Args:
            session_id: Session identifier

        Returns:
            Session statistics
        """
        if session_id not in self.active_sessions:
            logger.warning("Session not found", session_id=session_id)
            return {
                "status": "error",
                "message": "Session not found"
            }

        session = self.active_sessions[session_id]

        logger.info("Stopping monitoring session", session_id=session_id)

        if session["use_realtime_monitor"]:
            # Stop realtime monitor
            stats = await realtime_monitor.stop_monitoring()
        else:
            # Cancel continuous workflow task
            if session_id in self.tasks:
                self.tasks[session_id].cancel()
                try:
                    await self.tasks[session_id]
                except asyncio.CancelledError:
                    pass
                del self.tasks[session_id]

            stats = {
                "stopped_at": datetime.utcnow().isoformat()
            }

        # Update session
        session["status"] = "stopped"
        session["stopped_at"] = datetime.utcnow()

        # Remove from active sessions
        del self.active_sessions[session_id]

        return {
            "status": "success",
            "session": session,
            "stats": stats
        }

    async def _workflow_callback(
        self,
        user_id: str,
        permission_id: str,
        permissions: Dict[str, Any],
        strategy: str,
        strategy_params: Dict[str, Any],
        triggered_by: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Callback invoked by realtime monitor when opportunity detected.

        Args:
            user_id: User ID
            permission_id: Permission/VC ID
            permissions: Permission constraints
            strategy: Trading strategy
            strategy_params: Strategy parameters
            triggered_by: Opportunity that triggered workflow

        Returns:
            Workflow result
        """
        logger.info(
            "Workflow triggered by opportunity",
            user_id=user_id,
            opportunity_type=triggered_by.get("type")
        )

        try:
            # Run single-shot workflow
            result = await run_agent_workflow(
                user_id=user_id,
                wallet_address=permissions.get("wallet_address", ""),
                permission_id=permission_id,
                permissions=permissions,
                strategy=strategy,
                strategy_params=strategy_params,
                continuous_mode=False  # Single execution
            )

            return {
                "status": "success",
                "result": result
            }

        except Exception as e:
            logger.error("Workflow callback failed", error=str(e))
            return {
                "status": "error",
                "error": str(e)
            }

    async def _run_continuous_workflow(
        self,
        session_id: str,
        user_id: str,
        wallet_address: str,
        permission_id: str,
        permissions: Dict[str, Any],
        strategy: str,
        strategy_params: Dict[str, Any]
    ) -> None:
        """
        Run continuous workflow (cyclic graph mode).

        Args:
            session_id: Session identifier
            user_id: User ID
            wallet_address: MultiversX wallet address
            permission_id: Permission/VC ID
            permissions: Permission constraints
            strategy: Trading strategy
            strategy_params: Strategy parameters
        """
        try:
            logger.info(
                "Starting continuous workflow",
                session_id=session_id,
                user_id=user_id
            )

            # Run workflow in continuous mode
            result = await run_agent_workflow(
                user_id=user_id,
                wallet_address=wallet_address,
                permission_id=permission_id,
                permissions=permissions,
                strategy=strategy,
                strategy_params=strategy_params,
                continuous_mode=True,
                max_iterations=1000  # High limit for continuous operation
            )

            logger.info(
                "Continuous workflow completed",
                session_id=session_id,
                iterations=result.get("iteration_count", 0),
                status=result.get("workflow_status")
            )

            # Update session
            if session_id in self.active_sessions:
                self.active_sessions[session_id]["status"] = result.get("workflow_status")
                self.active_sessions[session_id]["final_result"] = result

        except asyncio.CancelledError:
            logger.info("Continuous workflow cancelled", session_id=session_id)
        except Exception as e:
            logger.error("Continuous workflow failed", session_id=session_id, error=str(e))

            # Update session with error
            if session_id in self.active_sessions:
                self.active_sessions[session_id]["status"] = "error"
                self.active_sessions[session_id]["error"] = str(e)

    def get_session_status(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session status."""
        return self.active_sessions.get(session_id)

    def get_all_sessions(self) -> Dict[str, Dict[str, Any]]:
        """Get all active sessions."""
        return self.active_sessions.copy()

    def get_monitoring_stats(self) -> Dict[str, Any]:
        """Get overall monitoring statistics."""
        return {
            "active_sessions": len(self.active_sessions),
            "sessions": list(self.active_sessions.keys()),
            "realtime_monitor_stats": realtime_monitor.get_stats()
        }


# Global service instance
background_task_manager = BackgroundTaskManager()
