"""API dependencies."""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
import structlog

logger = structlog.get_logger()

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:
    """
    Get current authenticated user from JWT token.

    This is a simplified version. In production, you would:
    1. Validate the JWT token
    2. Extract user information
    3. Check token expiration
    4. Verify user exists in database
    """
    # For now, return a mock user
    # TODO: Implement actual JWT validation
    return {
        "id": "mock-user-id",
        "email": "user@example.com",
        "wallet_address": "erd1..."
    }
