"""LangGraph agent state schema."""
from typing import TypedDict, List, Optional, Dict, Any
from datetime import datetime


class AgentState(TypedDict):
    """
    State shared across all agents in LangGraph workflow.

    This state is passed between agents and updated throughout the workflow.
    Supports both single-run and continuous (cyclic) operation modes.
    """

    # User context
    user_id: str
    wallet_address: str
    permission_id: str
    permissions: Dict[str, Any]

    # Market data
    market_analysis: Optional[Dict[str, Any]]
    price_feeds: Dict[str, float]
    opportunities: List[Dict[str, Any]]

    # Strategy
    strategy: str  # dca, grid, yield_optimizer, arbitrage
    strategy_params: Dict[str, Any]
    proposed_trades: List[Dict[str, Any]]

    # Risk management
    approved_trades: List[Dict[str, Any]]
    rejected_trades: List[Dict[str, Any]]
    risk_assessment: Dict[str, Any]

    # Execution
    executing_trades: List[Dict[str, Any]]
    executed_trades: List[Dict[str, Any]]
    failed_trades: List[Dict[str, Any]]

    # Coordination
    current_agent: str
    workflow_status: str  # running, waiting, completed, error, vc_invalid
    iteration_count: int
    continuous_mode: bool  # Enable cyclic workflow
    max_iterations: int  # Maximum iterations in continuous mode

    # AI Autonomy
    autonomy_level: str  # full_auto, semi_auto, manual
    user_preferences: Dict[str, Any]  # risk_tolerance, preferred_strategies, etc.
    strategy_recommendation: Optional[Dict[str, Any]]  # AI strategy recommendation
    current_portfolio: Optional[Dict[str, Any]]  # Current portfolio state

    # Messages (for agent communication)
    messages: List[Dict[str, Any]]

    # Errors
    errors: List[Dict[str, Any]]

    # VC Validation
    vc_validation_errors: List[str]

    # Timestamp
    timestamp: datetime
