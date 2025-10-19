"""Permissions API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime, timedelta
from decimal import Decimal
import uuid
import structlog

from src.services.database import get_db, database
from src.models.permission import Permission
from src.config.settings import settings

logger = structlog.get_logger()

router = APIRouter()

# In-memory storage for permissions when database is disabled
_memory_permissions: Dict[str, dict] = {}


class GrantPermissionRequest(BaseModel):
    """Request to grant agent permission."""
    agent_id: str
    max_trade_size: float
    max_daily_volume: float
    allowed_protocols: List[str] = ["xexchange", "ashswap", "onedex"]
    allowed_actions: List[str] = ["swap", "provide_liquidity", "remove_liquidity"]
    allowed_tokens: List[str] = ["EGLD", "USDC", "WEGLD", "MEX"]
    max_slippage: float = 0.01  # 1%
    stop_loss: float = 0.05  # 5%
    max_leverage: float = 1.0  # No leverage by default
    duration_hours: int = 24


class PermissionResponse(BaseModel):
    """Permission response."""
    id: str
    agent_id: str
    credential_id: str
    max_trade_size: float
    max_daily_volume: float
    allowed_protocols: List[str]
    allowed_actions: List[str]
    allowed_tokens: List[str]
    max_slippage: float
    stop_loss: float
    max_leverage: float
    granted_at: datetime
    expires_at: datetime
    revoked: bool
    daily_volume_used: float
    blockchain_tx: Optional[str] = None


@router.get("/", response_model=List[PermissionResponse])
async def get_permissions(
    user_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all permissions."""
    try:
        # Query active permissions
        query = select(Permission).where(Permission.revoked == False)

        if user_id:
            query = query.where(Permission.user_id == uuid.UUID(user_id))

        query = query.order_by(Permission.granted_at.desc())
        result = await db.execute(query)
        permissions = result.scalars().all()

        return [
            PermissionResponse(
                id=str(p.id),
                agent_id=str(p.agent_id),
                credential_id=p.credential_id,
                max_trade_size=float(p.max_trade_size),
                max_daily_volume=float(p.max_daily_volume),
                allowed_protocols=p.allowed_protocols,
                allowed_actions=p.allowed_actions,
                allowed_tokens=p.allowed_tokens,
                max_slippage=float(p.max_slippage),
                stop_loss=float(p.stop_loss),
                max_leverage=float(p.max_leverage),
                granted_at=p.granted_at,
                expires_at=p.expires_at,
                revoked=p.revoked,
                daily_volume_used=float(p.daily_volume_used or 0),
                blockchain_tx=p.blockchain_tx
            )
            for p in permissions
        ]
    except Exception as e:
        logger.error("get_permissions_error", error=str(e), error_type=type(e).__name__)
        # Return empty list instead of 500 error if tables don't exist yet
        return []


class GrantPermissionWithUserRequest(GrantPermissionRequest):
    user_id: Optional[str] = None  # Make optional with default


@router.post("/grant", response_model=PermissionResponse, status_code=status.HTTP_201_CREATED)
async def grant_permission(
    request: GrantPermissionWithUserRequest,
    db: AsyncSession = Depends(get_db)
):
    """Grant agent permission with verifiable credential."""
    try:
        # Use default user_id if not provided (for demo/testing)
        user_id = request.user_id or str(uuid.uuid4())

        # Generate credential ID
        credential_id = f"vc:hyperyield:{uuid.uuid4()}"

        # Create verifiable credential (simplified - in production, use proper W3C VC format)
        credential = {
            "@context": ["https://www.w3.org/2018/credentials/v1"],
            "type": ["VerifiableCredential", "AgentPermission"],
            "issuer": user_id,
            "issuanceDate": datetime.utcnow().isoformat(),
            "credentialSubject": {
                "id": request.agent_id,
                "maxTradeSize": request.max_trade_size,
                "maxDailyVolume": request.max_daily_volume,
                "allowedProtocols": request.allowed_protocols,
                "allowedActions": request.allowed_actions,
                "allowedTokens": request.allowed_tokens,
                "riskLimits": {
                    "maxSlippage": request.max_slippage,
                    "stopLoss": request.stop_loss,
                    "maxLeverage": request.max_leverage
                }
            }
        }

        # Calculate expiration
        expires_at = datetime.utcnow() + timedelta(hours=request.duration_hours)

        # Create permission
        permission = Permission(
            id=uuid.uuid4(),
            user_id=uuid.UUID(user_id),
            agent_id=uuid.UUID(request.agent_id),
            credential_id=credential_id,
            credential=credential,
            max_trade_size=Decimal(str(request.max_trade_size)),
            max_daily_volume=Decimal(str(request.max_daily_volume)),
            allowed_protocols=request.allowed_protocols,
            allowed_actions=request.allowed_actions,
            allowed_tokens=request.allowed_tokens,
            max_slippage=Decimal(str(request.max_slippage)),
            stop_loss=Decimal(str(request.stop_loss)),
            max_leverage=Decimal(str(request.max_leverage)),
            expires_at=expires_at,
            revoked=False,
            daily_volume_used=Decimal('0')
        )

        db.add(permission)
        await db.commit()
        await db.refresh(permission)

        logger.info(
            "permission_granted",
            user_id=user_id,
            permission_id=str(permission.id),
            agent_id=request.agent_id
        )

        return PermissionResponse(
            id=str(permission.id),
            agent_id=str(permission.agent_id),
            credential_id=permission.credential_id,
            max_trade_size=float(permission.max_trade_size),
            max_daily_volume=float(permission.max_daily_volume),
            allowed_protocols=permission.allowed_protocols,
            allowed_actions=permission.allowed_actions,
            allowed_tokens=permission.allowed_tokens,
            max_slippage=float(permission.max_slippage),
            stop_loss=float(permission.stop_loss),
            max_leverage=float(permission.max_leverage),
            granted_at=permission.granted_at,
            expires_at=permission.expires_at,
            revoked=permission.revoked,
            daily_volume_used=float(permission.daily_volume_used or 0),
            blockchain_tx=permission.blockchain_tx
        )

    except Exception as e:
        await db.rollback()
        error_msg = str(e) or f"{type(e).__name__}: {repr(e)}"
        logger.error("grant_permission_error", error=error_msg, error_type=type(e).__name__)

        # If database is not available, return helpful error
        if "timeout" in error_msg.lower() or "connection" in error_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database temporarily unavailable. Permissions require database connection."
            )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to grant permission: {error_msg}"
        )


@router.delete("/{permission_id}/revoke", status_code=status.HTTP_200_OK)
async def revoke_permission(
    permission_id: str,
    reason: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Revoke agent permission."""
    try:
        # Find permission
        result = await db.execute(
            select(Permission).where(Permission.id == uuid.UUID(permission_id))
        )
        permission = result.scalar_one_or_none()

        if not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Permission not found"
            )

        if permission.revoked:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Permission already revoked"
            )

        # Revoke permission
        permission.revoked = True
        permission.revoked_at = datetime.utcnow()
        permission.revoked_reason = reason or "User revoked"

        await db.commit()

        logger.info(
            "permission_revoked",
            permission_id=permission_id,
            reason=reason
        )

        return {
            "message": "Permission revoked successfully",
            "permission_id": permission_id,
            "revoked_at": permission.revoked_at.isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error("revoke_permission_error", error=str(e), permission_id=permission_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to revoke permission: {str(e)}"
        )


@router.get("/{permission_id}", response_model=PermissionResponse)
async def get_permission(
    permission_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get specific permission details."""
    try:
        result = await db.execute(
            select(Permission).where(Permission.id == uuid.UUID(permission_id))
        )
        permission = result.scalar_one_or_none()

        if not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Permission not found"
            )

        return PermissionResponse(
            id=str(permission.id),
            agent_id=str(permission.agent_id),
            credential_id=permission.credential_id,
            max_trade_size=float(permission.max_trade_size),
            max_daily_volume=float(permission.max_daily_volume),
            allowed_protocols=permission.allowed_protocols,
            allowed_actions=permission.allowed_actions,
            allowed_tokens=permission.allowed_tokens,
            max_slippage=float(permission.max_slippage),
            stop_loss=float(permission.stop_loss),
            max_leverage=float(permission.max_leverage),
            granted_at=permission.granted_at,
            expires_at=permission.expires_at,
            revoked=permission.revoked,
            daily_volume_used=float(permission.daily_volume_used or 0),
            blockchain_tx=permission.blockchain_tx
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_permission_error", error=str(e), permission_id=permission_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch permission"
        )
