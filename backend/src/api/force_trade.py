"""Force Trade API Endpoint.

Allows manual trade execution with comprehensive validation and safety checks.
"""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, validator
from typing import Dict, Any, Optional, List
from datetime import datetime
from decimal import Decimal
import structlog

from src.services.dex_operations import dex_operations
from src.services.vc_validator import vc_validator
from src.services.websocket_manager import connection_manager
from src.agents.risk_management import risk_management_agent
from src.agents.execution import execution_agent
from src.agents.state import AgentState

logger = structlog.get_logger()

router = APIRouter()


# Rate limiting store (in production, use Redis)
_rate_limit_store: Dict[str, List[datetime]] = {}
MAX_FORCE_TRADES_PER_HOUR = 10


class ForceTradeRequest(BaseModel):
    """Force trade request model."""
    session_id: str = Field(..., description="Active agent session ID")
    user_id: str = Field(..., description="User ID")
    permission_id: str = Field(..., description="Permission/VC ID")

    # Trade details
    action: str = Field(..., description="Trade action: swap, add_liquidity, remove_liquidity")
    from_token: str = Field(..., description="Source token ID")
    to_token: str = Field(..., description="Destination token ID")
    amount: float = Field(..., gt=0, description="Amount to trade")

    # Safety parameters
    max_slippage: Optional[float] = Field(1.0, ge=0, le=10, description="Maximum slippage % (0-10)")
    min_output: Optional[float] = Field(None, description="Minimum expected output")

    # Override flags (use with caution)
    bypass_risk_check: bool = Field(False, description="Bypass risk validation (dangerous)")

    @validator('action')
    def validate_action(cls, v):
        """Validate action type."""
        allowed_actions = ['swap', 'add_liquidity', 'remove_liquidity']
        if v not in allowed_actions:
            raise ValueError(f"Action must be one of: {allowed_actions}")
        return v


class ForceTradeResponse(BaseModel):
    """Force trade response model."""
    success: bool
    trade_id: str
    status: str
    message: str

    # Execution details
    tx_hash: Optional[str] = None
    actual_output: Optional[float] = None
    slippage: Optional[float] = None
    execution_time: Optional[float] = None
    gas_used: Optional[int] = None

    # Validation results
    risk_score: Optional[float] = None
    validation_warnings: List[str] = []

    # Trade details
    trade_details: Dict[str, Any] = {}

    timestamp: str


def check_rate_limit(user_id: str) -> bool:
    """Check if user has exceeded force trade rate limit.

    Args:
        user_id: User identifier

    Returns:
        True if within limit, False if exceeded
    """
    now = datetime.utcnow()
    hour_ago = now.timestamp() - 3600

    if user_id not in _rate_limit_store:
        _rate_limit_store[user_id] = []

    # Clean old entries
    _rate_limit_store[user_id] = [
        dt for dt in _rate_limit_store[user_id]
        if dt.timestamp() > hour_ago
    ]

    # Check limit
    if len(_rate_limit_store[user_id]) >= MAX_FORCE_TRADES_PER_HOUR:
        return False

    # Add new entry
    _rate_limit_store[user_id].append(now)
    return True


@router.post("/force-trade", response_model=ForceTradeResponse)
async def force_trade(request: ForceTradeRequest):
    """
    Execute a manual trade with comprehensive validation.

    This endpoint allows manual trade execution with:
    - Permission/VC validation
    - Rate limiting
    - Safety checks (max size, allowed tokens, slippage)
    - Optional risk validation
    - Real-time notifications

    Use Cases:
    - Emergency exits
    - Manual arbitrage opportunities
    - Testing strategies
    - Override autonomous agent decisions
    """
    try:
        logger.info(
            "force_trade_requested",
            session_id=request.session_id,
            user_id=request.user_id,
            action=request.action,
            amount=request.amount
        )

        # Step 1: Rate limiting
        if not check_rate_limit(request.user_id):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded: Maximum {MAX_FORCE_TRADES_PER_HOUR} force trades per hour"
            )

        # Step 2: Validate permission/VC
        # In production, fetch actual permissions from database
        permissions = {
            "max_trade_size": 1000,
            "allowed_protocols": ["xExchange", "JewelSwap", "Autoscale"],
            "max_slippage": 0.5,
            "allowed_tokens": [
                "EGLD-000000", "USDC-c76f1f", "MEX-455c57",
                "WEGLD-bd4d79", "USDT-f8c08c"
            ]
        }

        vc_validation = await vc_validator.validate_vc(
            request.permission_id,
            permissions
        )

        if not vc_validation["valid"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission validation failed: {', '.join(vc_validation.get('errors', []))}"
            )

        # Step 3: Safety checks
        validation_warnings = []

        # Check trade size
        max_trade_size = permissions.get("max_trade_size", 1000)
        if request.amount > max_trade_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Trade amount ${request.amount} exceeds maximum ${max_trade_size}"
            )

        # Check allowed tokens
        allowed_tokens = permissions.get("allowed_tokens", [])
        if request.from_token not in allowed_tokens:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Token {request.from_token} not in allowed list"
            )
        if request.to_token not in allowed_tokens:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Token {request.to_token} not in allowed list"
            )

        # Check slippage
        max_slippage = permissions.get("max_slippage", 0.5)
        if request.max_slippage > max_slippage:
            validation_warnings.append(
                f"Slippage {request.max_slippage}% exceeds recommended {max_slippage}%"
            )

        # Step 4: Create trade proposal
        trade_proposal = {
            "action": request.action,
            "from_token": request.from_token,
            "to_token": request.to_token,
            "amount": request.amount,
            "max_slippage": request.max_slippage,
            "expected_output": 0,  # Will be calculated
            "pair_address": "",  # Will be determined
            "force_trade": True,
            "user_id": request.user_id,
            "session_id": request.session_id
        }

        # Step 5: Estimate output
        try:
            if request.action == "swap":
                expected_output, min_output = await dex_operations.estimate_swap_output(
                    request.from_token,
                    request.to_token,
                    Decimal(str(request.amount)),
                    Decimal(str(request.max_slippage))
                )

                trade_proposal["expected_output"] = float(expected_output)
                trade_proposal["min_output"] = float(min_output)

                # Check user-provided min_output
                if request.min_output and float(min_output) < request.min_output:
                    validation_warnings.append(
                        f"Estimated min output {min_output} below requested {request.min_output}"
                    )
        except Exception as e:
            logger.error("estimate_output_failed", error=str(e))
            validation_warnings.append(f"Output estimation failed: {str(e)}")

        # Step 6: Risk validation (unless bypassed)
        risk_score = 0.0

        if not request.bypass_risk_check:
            # Create minimal state for risk validation
            risk_state: AgentState = {
                "user_id": request.user_id,
                "wallet_address": "erd1...",  # Would fetch from session
                "permission_id": request.permission_id,
                "permissions": permissions,
                "market_analysis": None,
                "price_feeds": {},
                "opportunities": [],
                "strategy": "manual",
                "strategy_params": {},
                "proposed_trades": [trade_proposal],
                "approved_trades": [],
                "rejected_trades": [],
                "risk_assessment": {},
                "executing_trades": [],
                "executed_trades": [],
                "failed_trades": [],
                "current_agent": "risk_management",
                "workflow_status": "running",
                "iteration_count": 0,
                "continuous_mode": False,
                "max_iterations": 1,
                "autonomy_level": "manual",
                "user_preferences": {},
                "strategy_recommendation": None,
                "current_portfolio": None,
                "messages": [],
                "errors": [],
                "vc_validation_errors": [],
                "timestamp": datetime.utcnow()
            }

            # Run risk validation
            risk_state = await risk_management_agent.validate(risk_state)

            # Check if trade approved
            if len(risk_state["approved_trades"]) == 0:
                rejection_reason = "Unknown reason"
                if risk_state["rejected_trades"]:
                    rejection_reason = risk_state["rejected_trades"][0].get(
                        "rejection_reason",
                        rejection_reason
                    )

                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Trade rejected by risk management: {rejection_reason}"
                )

            # Get risk score
            risk_assessment = risk_state.get("risk_assessment", {})
            risk_score = risk_assessment.get("trade_risk_scores", [0])[0]

            if risk_score > 0.7:
                validation_warnings.append(
                    f"High risk score: {risk_score:.2f}"
                )
        else:
            validation_warnings.append("Risk check bypassed - use with extreme caution")
            logger.warning(
                "risk_check_bypassed",
                user_id=request.user_id,
                trade=trade_proposal
            )

        # Step 7: Execute trade
        execution_state: AgentState = {
            "user_id": request.user_id,
            "wallet_address": "erd1...",
            "permission_id": request.permission_id,
            "permissions": permissions,
            "market_analysis": None,
            "price_feeds": {},
            "opportunities": [],
            "strategy": "manual",
            "strategy_params": {},
            "proposed_trades": [],
            "approved_trades": [trade_proposal],
            "rejected_trades": [],
            "risk_assessment": {},
            "executing_trades": [],
            "executed_trades": [],
            "failed_trades": [],
            "current_agent": "execution",
            "workflow_status": "running",
            "iteration_count": 0,
            "continuous_mode": False,
            "max_iterations": 1,
            "autonomy_level": "manual",
            "user_preferences": {},
            "strategy_recommendation": None,
            "current_portfolio": None,
            "messages": [],
            "errors": [],
            "vc_validation_errors": [],
            "timestamp": datetime.utcnow()
        }

        execution_state = await execution_agent.execute(execution_state)

        # Check execution result
        executed_trades = execution_state.get("executed_trades", [])
        failed_trades = execution_state.get("failed_trades", [])

        if executed_trades:
            trade_result = executed_trades[0]

            # Broadcast trade notification via WebSocket
            await connection_manager.broadcast_trade_notification(
                session_id=request.session_id,
                trade_data=trade_result
            )

            logger.info(
                "force_trade_executed",
                user_id=request.user_id,
                tx_hash=trade_result.get("tx_hash"),
                amount=request.amount
            )

            return ForceTradeResponse(
                success=True,
                trade_id=trade_result.get("tx_hash", "unknown"),
                status="executed",
                message="Trade executed successfully",
                tx_hash=trade_result.get("tx_hash"),
                actual_output=trade_result.get("actual_output"),
                slippage=trade_result.get("slippage"),
                execution_time=trade_result.get("execution_time"),
                gas_used=trade_result.get("gas_limit"),
                risk_score=risk_score,
                validation_warnings=validation_warnings,
                trade_details=trade_result,
                timestamp=datetime.utcnow().isoformat()
            )

        elif failed_trades:
            trade_result = failed_trades[0]
            error_msg = trade_result.get("error", "Unknown error")

            logger.error(
                "force_trade_failed",
                user_id=request.user_id,
                error=error_msg
            )

            return ForceTradeResponse(
                success=False,
                trade_id="failed",
                status="failed",
                message=f"Trade execution failed: {error_msg}",
                risk_score=risk_score,
                validation_warnings=validation_warnings,
                trade_details=trade_result,
                timestamp=datetime.utcnow().isoformat()
            )

        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Trade execution produced no result"
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "force_trade_error",
            user_id=request.user_id,
            error=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Force trade failed: {str(e)}"
        )


@router.get("/force-trade/rate-limit/{user_id}")
async def get_rate_limit_status(user_id: str):
    """Get current rate limit status for user.

    Args:
        user_id: User identifier

    Returns:
        Rate limit status
    """
    now = datetime.utcnow()
    hour_ago = now.timestamp() - 3600

    if user_id not in _rate_limit_store:
        trades_this_hour = 0
    else:
        trades_this_hour = len([
            dt for dt in _rate_limit_store[user_id]
            if dt.timestamp() > hour_ago
        ])

    remaining = MAX_FORCE_TRADES_PER_HOUR - trades_this_hour

    return {
        "user_id": user_id,
        "max_trades_per_hour": MAX_FORCE_TRADES_PER_HOUR,
        "trades_this_hour": trades_this_hour,
        "remaining": max(0, remaining),
        "limit_exceeded": remaining <= 0,
        "timestamp": now.isoformat()
    }
