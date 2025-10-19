"""LangGraph workflow for multi-agent coordination."""
from langgraph.graph import StateGraph, END
from datetime import datetime
import structlog

from src.agents.state import AgentState
from src.agents.market_analysis import market_analysis_agent
from src.agents.strategy import strategy_agent
from src.agents.risk_management import risk_management_agent
from src.agents.execution import execution_agent
from src.services.vc_validator import vc_validator

logger = structlog.get_logger()


def create_agent_workflow(continuous_mode: bool = False) -> StateGraph:
    """
    Create LangGraph workflow for agent coordination.

    Workflow (Single-run mode):
    1. Market Analysis -> Analyze market conditions
    2. Strategy -> Propose trades
    3. Risk Management -> Validate trades
    4. Execution (conditional) -> Execute approved trades
    5. END

    Workflow (Continuous mode):
    1. Market Analysis -> Analyze market conditions
    2. Strategy -> Propose trades
    3. Risk Management -> Validate trades
    4. Execution (conditional) -> Execute approved trades
    5. Check VC Validity -> If valid, loop back to Market Analysis
    6. If VC invalid or max iterations reached, END

    Args:
        continuous_mode: If True, creates cyclic workflow that loops back to market analysis
    """

    # Create workflow graph
    workflow = StateGraph(AgentState)

    # Add agent nodes (use _node suffix to avoid state key conflicts)
    workflow.add_node("market_analyzer", market_analysis_agent.analyze)
    workflow.add_node("strategy_planner", strategy_agent.execute)
    workflow.add_node("risk_validator", risk_management_agent.validate)
    workflow.add_node("trade_executor", execution_agent.execute)

    # Define edges (flow)
    workflow.set_entry_point("market_analyzer")
    workflow.add_edge("market_analyzer", "strategy_planner")
    workflow.add_edge("strategy_planner", "risk_validator")

    # Conditional edge: only execute if trades approved
    def should_execute(state: AgentState) -> str:
        """Determine if execution should proceed."""
        if len(state.get("approved_trades", [])) > 0:
            logger.info("Proceeding to execution", approved_count=len(state["approved_trades"]))
            return "execution"
        else:
            logger.info("No approved trades, ending workflow")
            return END

    workflow.add_conditional_edges(
        "risk_validator",
        should_execute,
        {
            "execution": "trade_executor",
            END: END
        }
    )

    if continuous_mode:
        # Continuous mode: Check VC validity and loop back or end
        async def should_continue(state: AgentState) -> str:
            """
            Determine if workflow should continue (cyclic behavior).

            Checks:
            1. VC/Permission validity
            2. Max iteration limit
            3. Continuous mode flag in state
            """
            # Check if continuous mode is enabled in state
            if not state.get("continuous_mode", False):
                logger.info("Continuous mode disabled, ending workflow")
                return END

            # Check iteration limit
            max_iterations = state.get("max_iterations", 100)
            current_iteration = state.get("iteration_count", 0)

            if current_iteration >= max_iterations:
                logger.warning(
                    "Max iterations reached, ending workflow",
                    iterations=current_iteration,
                    max=max_iterations
                )
                return END

            # Validate VC/Permission
            permission_id = state.get("permission_id")
            permissions = state.get("permissions", {})

            validation_result = await vc_validator.validate_vc(
                permission_id,
                permissions
            )

            if not validation_result["valid"]:
                logger.warning(
                    "VC no longer valid, ending workflow",
                    permission_id=permission_id,
                    errors=validation_result.get("errors", [])
                )
                state["workflow_status"] = "vc_invalid"
                state["vc_validation_errors"] = validation_result.get("errors", [])
                return END

            # Increment iteration count
            state["iteration_count"] = current_iteration + 1

            logger.info(
                "VC valid, continuing to next iteration",
                iteration=state["iteration_count"],
                permission_id=permission_id
            )

            return "continue"

        # Add conditional edge from execution
        workflow.add_conditional_edges(
            "trade_executor",
            should_continue,
            {
                "continue": "market_analyzer",  # Loop back to market analysis
                END: END
            }
        )
    else:
        # Single-run mode: End after execution
        workflow.add_edge("trade_executor", END)

    return workflow


def create_initial_state(
    user_id: str,
    wallet_address: str,
    permission_id: str,
    permissions: dict,
    strategy: str,
    strategy_params: dict,
    continuous_mode: bool = False,
    max_iterations: int = 100
) -> AgentState:
    """
    Create initial agent state.

    Args:
        user_id: User ID
        wallet_address: MultiversX wallet address
        permission_id: Permission/VC ID
        permissions: Permission constraints
        strategy: Trading strategy
        strategy_params: Strategy parameters
        continuous_mode: Enable continuous operation (cyclic workflow)
        max_iterations: Maximum iterations in continuous mode
    """
    return {
        # User context
        "user_id": user_id,
        "wallet_address": wallet_address,
        "permission_id": permission_id,
        "permissions": permissions,

        # Market data
        "market_analysis": None,
        "price_feeds": {},
        "opportunities": [],

        # Strategy
        "strategy": strategy,
        "strategy_params": strategy_params,
        "proposed_trades": [],

        # Risk management
        "approved_trades": [],
        "rejected_trades": [],
        "risk_assessment": {},

        # Execution
        "executing_trades": [],
        "executed_trades": [],
        "failed_trades": [],

        # Coordination
        "current_agent": "initializing",
        "workflow_status": "running",
        "iteration_count": 0,
        "continuous_mode": continuous_mode,
        "max_iterations": max_iterations,

        # Messages
        "messages": [],

        # Errors
        "errors": [],

        # Timestamp
        "timestamp": datetime.utcnow(),

        # VC validation
        "vc_validation_errors": []
    }


async def run_agent_workflow(
    user_id: str,
    wallet_address: str,
    permission_id: str,
    permissions: dict,
    strategy: str,
    strategy_params: dict,
    continuous_mode: bool = False,
    max_iterations: int = 100
) -> AgentState:
    """
    Run complete agent workflow.

    Args:
        user_id: User ID
        wallet_address: MultiversX wallet address
        permission_id: Permission ID
        permissions: Permission constraints
        strategy: Trading strategy (dca, grid, yield_optimizer, arbitrage)
        strategy_params: Strategy parameters
        continuous_mode: Enable continuous operation (cyclic workflow)
        max_iterations: Maximum iterations in continuous mode

    Returns:
        Final agent state with results
    """
    try:
        logger.info(
            "Starting agent workflow",
            user_id=user_id,
            strategy=strategy,
            continuous_mode=continuous_mode
        )

        # Create workflow with continuous mode support
        workflow = create_agent_workflow(continuous_mode=continuous_mode)
        app = workflow.compile()

        # Create initial state
        initial_state = create_initial_state(
            user_id=user_id,
            wallet_address=wallet_address,
            permission_id=permission_id,
            permissions=permissions,
            strategy=strategy,
            strategy_params=strategy_params,
            continuous_mode=continuous_mode,
            max_iterations=max_iterations
        )

        # Run workflow
        final_state = await app.ainvoke(initial_state)

        # Set final status
        if final_state.get("workflow_status") != "vc_invalid":
            final_state["workflow_status"] = "completed"

        logger.info(
            "Agent workflow completed",
            user_id=user_id,
            iterations=final_state.get("iteration_count", 0),
            executed_trades=len(final_state.get("executed_trades", [])),
            failed_trades=len(final_state.get("failed_trades", [])),
            errors=len(final_state.get("errors", [])),
            final_status=final_state["workflow_status"]
        )

        return final_state

    except Exception as e:
        logger.error("Agent workflow failed", user_id=user_id, error=str(e))
        raise


# Export compiled workflows
agent_workflow = create_agent_workflow(continuous_mode=False).compile()
agent_workflow_continuous = create_agent_workflow(continuous_mode=True).compile()
