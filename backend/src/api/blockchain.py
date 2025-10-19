"""Blockchain and Smart Contract API endpoints."""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
import structlog

from src.services.smart_contract_service import smart_contract_service
from src.api.deps import get_current_user

logger = structlog.get_logger()

router = APIRouter()


# Request/Response Models
class VerifyPermissionRequest(BaseModel):
    """Request to verify trading permission."""
    user_address: str = Field(..., description="MultiversX wallet address")
    token_id: str = Field(..., description="Token identifier (e.g., WEGLD-bd4d79)")
    amount: int = Field(..., gt=0, description="Amount in smallest denomination")


class VerifyPermissionResponse(BaseModel):
    """Response from permission verification."""
    allowed: bool
    reason: str
    verified_on_chain: bool
    contract_address: Optional[str] = None
    error: Optional[str] = None


class ValidateTradeRequest(BaseModel):
    """Request to validate trade parameters."""
    from_token: str = Field(..., description="Source token identifier")
    to_token: str = Field(..., description="Destination token identifier")
    amount_in: int = Field(..., gt=0, description="Input amount in smallest denomination")
    amount_out_min: int = Field(..., gt=0, description="Minimum output amount")
    user_address: str = Field(..., description="User's MultiversX address")


class ValidateTradeResponse(BaseModel):
    """Response from trade validation."""
    valid: bool
    reason: Optional[str] = None
    expected_amount_out: Optional[int] = None
    slippage_ok: Optional[bool] = None
    permission_verified: Optional[bool] = None
    error: Optional[str] = None


class CreateSwapRequest(BaseModel):
    """Request to create swap transaction."""
    user_address: str = Field(..., description="User's MultiversX address")
    from_token: str = Field(..., description="Source token identifier")
    to_token: str = Field(..., description="Destination token identifier")
    amount_in: int = Field(..., gt=0, description="Input amount in smallest denomination")
    amount_out_min: int = Field(..., gt=0, description="Minimum output amount")
    deadline: Optional[int] = Field(None, description="Transaction deadline timestamp")


class CreateSwapResponse(BaseModel):
    """Response with transaction to sign."""
    transaction: Dict[str, Any]
    serialized_for_signing: str
    audit_trail_id: str
    expected_amount_out: int


class TransactionStatusResponse(BaseModel):
    """Response with transaction status."""
    hash: str
    status: str
    is_completed: Optional[bool] = None
    is_successful: Optional[bool] = None
    error: Optional[str] = None


class AuditTrailResponse(BaseModel):
    """Response with audit trail entry."""
    id: str
    type: str
    user_address: str
    timestamp: str
    network: str
    details: Dict[str, Any]
    status: str


# API Endpoints
@router.post("/verify-permission", response_model=VerifyPermissionResponse)
async def verify_trading_permission(
    request: VerifyPermissionRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Verify if a user has permission to trade a specific token on-chain.

    This endpoint queries the permission contract to check if the user
    is authorized to trade the specified token amount.
    """
    try:
        logger.info(
            "Verifying trading permission",
            user=request.user_address,
            token=request.token_id,
            amount=request.amount
        )

        result = await smart_contract_service.verify_trading_permission(
            user_address=request.user_address,
            token_id=request.token_id,
            amount=request.amount
        )

        return VerifyPermissionResponse(**result)

    except Exception as e:
        logger.error("Permission verification failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Permission verification failed: {str(e)}"
        )


@router.post("/validate-trade", response_model=ValidateTradeResponse)
async def validate_trade_parameters(
    request: ValidateTradeRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Validate trade parameters on-chain before execution.

    This endpoint:
    1. Checks user has trading permission
    2. Queries xExchange router for expected output
    3. Validates slippage tolerance
    """
    try:
        logger.info(
            "Validating trade parameters",
            from_token=request.from_token,
            to_token=request.to_token,
            amount_in=request.amount_in
        )

        result = await smart_contract_service.validate_trade_parameters(
            from_token=request.from_token,
            to_token=request.to_token,
            amount_in=request.amount_in,
            amount_out_min=request.amount_out_min,
            user_address=request.user_address
        )

        return ValidateTradeResponse(**result)

    except Exception as e:
        logger.error("Trade validation failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Trade validation failed: {str(e)}"
        )


@router.post("/create-swap", response_model=CreateSwapResponse)
async def create_swap_transaction(
    request: CreateSwapRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Create a swap transaction ready for signing.

    This endpoint:
    1. Validates trade parameters and permissions
    2. Creates audit trail entry
    3. Builds transaction for xExchange router
    4. Returns serialized transaction for user to sign

    The returned transaction must be signed by the user's wallet
    before broadcasting to the network.
    """
    try:
        logger.info(
            "Creating swap transaction",
            user=request.user_address,
            from_token=request.from_token,
            to_token=request.to_token
        )

        result = await smart_contract_service.create_swap_transaction(
            user_address=request.user_address,
            from_token=request.from_token,
            to_token=request.to_token,
            amount_in=request.amount_in,
            amount_out_min=request.amount_out_min,
            deadline=request.deadline
        )

        return CreateSwapResponse(**result)

    except ValueError as e:
        logger.warning("Invalid trade parameters", error=str(e))
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("Swap transaction creation failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create swap transaction: {str(e)}"
        )


@router.get("/transaction/{tx_hash}", response_model=TransactionStatusResponse)
async def get_transaction_status(
    tx_hash: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get the status of a blockchain transaction.

    This endpoint queries the MultiversX network to get the current
    status of a transaction by its hash.
    """
    try:
        logger.info("Checking transaction status", tx_hash=tx_hash)

        result = await smart_contract_service.verify_transaction_status(tx_hash)

        return TransactionStatusResponse(**result)

    except Exception as e:
        logger.error("Failed to get transaction status", tx_hash=tx_hash, error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get transaction status: {str(e)}"
        )


@router.post("/audit/update")
async def update_audit_trail(
    audit_id: str,
    transaction_hash: Optional[str] = None,
    status: str = "completed",
    result: Optional[Dict] = None,
    current_user: dict = Depends(get_current_user)
):
    """
    Update an audit trail entry with transaction results.

    This endpoint should be called after a transaction is broadcast
    to update the audit trail with the transaction hash and status.
    """
    try:
        logger.info("Updating audit trail", audit_id=audit_id, status=status)

        await smart_contract_service.update_audit_trail(
            audit_id=audit_id,
            transaction_hash=transaction_hash,
            status=status,
            result=result
        )

        return {"success": True, "audit_id": audit_id, "status": status}

    except Exception as e:
        logger.error("Failed to update audit trail", audit_id=audit_id, error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update audit trail: {str(e)}"
        )


@router.get("/health")
async def blockchain_health():
    """
    Health check for blockchain integration.

    Returns the status of MultiversX network connection and
    configured contracts.
    """
    try:
        return {
            "status": "healthy",
            "network": smart_contract_service.chain_id,
            "permission_contract_configured": smart_contract_service.permission_contract_address is not None,
            "xexchange_router_configured": smart_contract_service.xexchange_router_address is not None
        }
    except Exception as e:
        logger.error("Blockchain health check failed", error=str(e))
        return {
            "status": "unhealthy",
            "error": str(e)
        }
