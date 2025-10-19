"""Agent Status Tracker.

Tracks all agent activities, thinking/reasoning, and performance metrics.
Provides real-time status queries and historical data.
"""
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from collections import deque
from dataclasses import dataclass, field, asdict
import structlog
from enum import Enum

logger = structlog.get_logger()


class AgentType(str, Enum):
    """Agent types in the trading system."""
    MARKET_ANALYSIS = "market_analysis"
    STRATEGY = "strategy"
    RISK_MANAGEMENT = "risk_management"
    EXECUTION = "execution"


class ActivityType(str, Enum):
    """Types of agent activities."""
    THINKING = "thinking"
    ACTION = "action"
    DECISION = "decision"
    ERROR = "error"
    INFO = "info"


@dataclass
class AgentActivity:
    """Single agent activity record."""
    session_id: str
    agent_type: AgentType
    activity_type: ActivityType
    message: str
    data: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = asdict(self)
        result['timestamp'] = self.timestamp.isoformat()
        result['agent_type'] = self.agent_type.value
        result['activity_type'] = self.activity_type.value
        return result


@dataclass
class AgentStatus:
    """Current status of an agent."""
    session_id: str
    agent_type: AgentType
    status: str  # idle, working, waiting, error
    current_task: Optional[str] = None
    last_activity: Optional[datetime] = None
    activities_count: int = 0
    errors_count: int = 0
    performance_metrics: Dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = asdict(self)
        result['agent_type'] = self.agent_type.value
        if self.last_activity:
            result['last_activity'] = self.last_activity.isoformat()
        return result


class AgentStatusTracker:
    """
    Tracks agent activities and status across all sessions.

    Features:
    - Real-time activity logging
    - Agent thinking/reasoning capture
    - Performance metrics tracking
    - Historical activity storage
    - Status queries and analytics
    """

    def __init__(self, max_activities_per_session: int = 1000):
        """Initialize tracker.

        Args:
            max_activities_per_session: Maximum activities to store per session
        """
        # Session activities: session_id -> deque of activities
        self._activities: Dict[str, deque] = {}

        # Current agent status: session_id -> agent_type -> status
        self._agent_status: Dict[str, Dict[str, AgentStatus]] = {}

        # Session metadata
        self._sessions: Dict[str, Dict[str, Any]] = {}

        # Configuration
        self._max_activities = max_activities_per_session

        # Global statistics
        self._total_activities = 0
        self._total_errors = 0

    def register_session(
        self,
        session_id: str,
        user_id: str,
        strategy: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Register a new agent session.

        Args:
            session_id: Unique session identifier
            user_id: User identifier
            strategy: Trading strategy
            metadata: Additional session metadata
        """
        self._sessions[session_id] = {
            "user_id": user_id,
            "strategy": strategy,
            "started_at": datetime.utcnow(),
            "metadata": metadata or {},
            "status": "active"
        }

        self._activities[session_id] = deque(maxlen=self._max_activities)
        self._agent_status[session_id] = {}

        # Initialize status for all agent types
        for agent_type in AgentType:
            self._agent_status[session_id][agent_type.value] = AgentStatus(
                session_id=session_id,
                agent_type=agent_type,
                status="idle"
            )

        logger.info(
            "session_registered",
            session_id=session_id,
            user_id=user_id,
            strategy=strategy
        )

    def log_activity(
        self,
        session_id: str,
        agent_type: AgentType,
        activity_type: ActivityType,
        message: str,
        data: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log an agent activity.

        Args:
            session_id: Session identifier
            agent_type: Type of agent
            activity_type: Type of activity
            message: Activity message
            data: Additional activity data
        """
        if session_id not in self._activities:
            logger.warning(
                "activity_for_unknown_session",
                session_id=session_id
            )
            return

        activity = AgentActivity(
            session_id=session_id,
            agent_type=agent_type,
            activity_type=activity_type,
            message=message,
            data=data or {}
        )

        self._activities[session_id].append(activity)
        self._total_activities += 1

        # Update agent status
        agent_status = self._agent_status[session_id].get(agent_type.value)
        if agent_status:
            agent_status.last_activity = activity.timestamp
            agent_status.activities_count += 1

            if activity_type == ActivityType.ERROR:
                agent_status.errors_count += 1
                self._total_errors += 1
                agent_status.status = "error"
            elif activity_type == ActivityType.THINKING:
                agent_status.status = "working"
                agent_status.current_task = message
            elif activity_type == ActivityType.ACTION:
                agent_status.status = "working"

        logger.debug(
            "activity_logged",
            session_id=session_id,
            agent=agent_type.value,
            type=activity_type.value,
            message=message[:100]
        )

    def log_thinking(
        self,
        session_id: str,
        agent_type: AgentType,
        thought: str,
        reasoning: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log agent thinking/reasoning.

        Args:
            session_id: Session identifier
            agent_type: Type of agent
            thought: Agent's thought/reasoning
            reasoning: Additional reasoning data
        """
        self.log_activity(
            session_id=session_id,
            agent_type=agent_type,
            activity_type=ActivityType.THINKING,
            message=thought,
            data=reasoning or {}
        )

    def log_decision(
        self,
        session_id: str,
        agent_type: AgentType,
        decision: str,
        decision_data: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log agent decision.

        Args:
            session_id: Session identifier
            agent_type: Type of agent
            decision: Decision description
            decision_data: Decision details
        """
        self.log_activity(
            session_id=session_id,
            agent_type=agent_type,
            activity_type=ActivityType.DECISION,
            message=decision,
            data=decision_data or {}
        )

    def log_error(
        self,
        session_id: str,
        agent_type: AgentType,
        error: str,
        error_data: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log agent error.

        Args:
            session_id: Session identifier
            agent_type: Type of agent
            error: Error description
            error_data: Error details
        """
        self.log_activity(
            session_id=session_id,
            agent_type=agent_type,
            activity_type=ActivityType.ERROR,
            message=error,
            data=error_data or {}
        )

    def update_status(
        self,
        session_id: str,
        agent_type: AgentType,
        status: str,
        current_task: Optional[str] = None
    ) -> None:
        """Update agent status.

        Args:
            session_id: Session identifier
            agent_type: Type of agent
            status: New status
            current_task: Current task description
        """
        if session_id not in self._agent_status:
            return

        agent_status = self._agent_status[session_id].get(agent_type.value)
        if agent_status:
            agent_status.status = status
            agent_status.current_task = current_task
            agent_status.last_activity = datetime.utcnow()

    def update_metrics(
        self,
        session_id: str,
        agent_type: AgentType,
        metrics: Dict[str, float]
    ) -> None:
        """Update agent performance metrics.

        Args:
            session_id: Session identifier
            agent_type: Type of agent
            metrics: Performance metrics to update
        """
        if session_id not in self._agent_status:
            return

        agent_status = self._agent_status[session_id].get(agent_type.value)
        if agent_status:
            agent_status.performance_metrics.update(metrics)

    def get_session_activities(
        self,
        session_id: str,
        agent_type: Optional[AgentType] = None,
        activity_type: Optional[ActivityType] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get activities for a session.

        Args:
            session_id: Session identifier
            agent_type: Filter by agent type
            activity_type: Filter by activity type
            limit: Maximum activities to return

        Returns:
            List of activity dictionaries
        """
        if session_id not in self._activities:
            return []

        activities = list(self._activities[session_id])

        # Apply filters
        if agent_type:
            activities = [a for a in activities if a.agent_type == agent_type]

        if activity_type:
            activities = [a for a in activities if a.activity_type == activity_type]

        # Sort by timestamp (most recent first)
        activities.sort(key=lambda a: a.timestamp, reverse=True)

        # Apply limit
        activities = activities[:limit]

        return [a.to_dict() for a in activities]

    def get_agent_status(
        self,
        session_id: str,
        agent_type: Optional[AgentType] = None
    ) -> Dict[str, Any]:
        """Get current agent status.

        Args:
            session_id: Session identifier
            agent_type: Specific agent type (if None, returns all)

        Returns:
            Agent status dictionary
        """
        if session_id not in self._agent_status:
            return {}

        if agent_type:
            status = self._agent_status[session_id].get(agent_type.value)
            return status.to_dict() if status else {}

        # Return all agent statuses
        return {
            agent: status.to_dict()
            for agent, status in self._agent_status[session_id].items()
        }

    def get_session_summary(self, session_id: str) -> Dict[str, Any]:
        """Get comprehensive session summary.

        Args:
            session_id: Session identifier

        Returns:
            Session summary dictionary
        """
        if session_id not in self._sessions:
            return {}

        session = self._sessions[session_id]
        activities = self._activities.get(session_id, deque())

        # Calculate activity statistics
        total_activities = len(activities)
        activities_by_type = {}
        for activity in activities:
            act_type = activity.activity_type.value
            activities_by_type[act_type] = activities_by_type.get(act_type, 0) + 1

        # Get agent statuses
        agent_statuses = self.get_agent_status(session_id)

        # Calculate session duration
        started_at = session["started_at"]
        duration_seconds = (datetime.utcnow() - started_at).total_seconds()

        return {
            "session_id": session_id,
            "user_id": session["user_id"],
            "strategy": session["strategy"],
            "status": session["status"],
            "started_at": started_at.isoformat(),
            "duration_seconds": duration_seconds,
            "total_activities": total_activities,
            "activities_by_type": activities_by_type,
            "agent_statuses": agent_statuses,
            "metadata": session["metadata"]
        }

    def get_recent_thinking(
        self,
        session_id: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Get recent agent thinking/reasoning.

        Args:
            session_id: Session identifier
            limit: Maximum thoughts to return

        Returns:
            List of thinking activities
        """
        return self.get_session_activities(
            session_id=session_id,
            activity_type=ActivityType.THINKING,
            limit=limit
        )

    def close_session(self, session_id: str) -> None:
        """Close a session.

        Args:
            session_id: Session identifier
        """
        if session_id in self._sessions:
            self._sessions[session_id]["status"] = "closed"
            self._sessions[session_id]["closed_at"] = datetime.utcnow()

            # Update all agent statuses to idle
            for agent_status in self._agent_status[session_id].values():
                agent_status.status = "idle"
                agent_status.current_task = None

            logger.info("session_closed", session_id=session_id)

    def get_global_stats(self) -> Dict[str, Any]:
        """Get global tracker statistics.

        Returns:
            Global statistics dictionary
        """
        active_sessions = sum(
            1 for s in self._sessions.values() if s["status"] == "active"
        )

        return {
            "total_sessions": len(self._sessions),
            "active_sessions": active_sessions,
            "total_activities": self._total_activities,
            "total_errors": self._total_errors,
            "average_activities_per_session": (
                self._total_activities / len(self._sessions)
                if self._sessions else 0
            )
        }


# Global instance
agent_status_tracker = AgentStatusTracker()
