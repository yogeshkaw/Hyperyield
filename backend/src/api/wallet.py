"""Wallet API endpoints for demo/devnet wallets."""
from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from typing import Optional, Dict, List
import structlog

from src.services.wallet_service import wallet_service

logger = structlog.get_logger()

router = APIRouter()


class ConnectWalletRequest(BaseModel):
    """Request model for wallet connection."""
    method: str = "extension"  # extension, walletconnect, ledger, web
    address: Optional[str] = None


class ConnectWalletResponse(BaseModel):
    """Response model for wallet connection."""
    address: str
    balance: float
    method: str
    network: str
    connected_at: str
    tokens: List[Dict]


class WalletBalanceResponse(BaseModel):
    """Response model for wallet balance."""
    address: str
    balance: float
    tokens: List[Dict]
    network: str


@router.post("/connect", response_model=ConnectWalletResponse)
async def connect_wallet(request: ConnectWalletRequest):
    """
    Connect a demo/devnet wallet.

    This endpoint simulates wallet connection for demo purposes.
    In production, this would integrate with MultiversX DeFi Wallet SDK.
    """
    try:
        wallet_info = await wallet_service.connect_wallet(
            method=request.method,
            address=request.address
        )

        return ConnectWalletResponse(**wallet_info)

    except Exception as e:
        logger.error("Wallet connection failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/balance/{address}", response_model=WalletBalanceResponse)
async def get_wallet_balance(address: str):
    """
    Get wallet balance for a given address.

    Returns demo data for devnet/testing.
    """
    try:
        balance = await wallet_service.get_wallet_balance(address)
        return WalletBalanceResponse(**balance)

    except Exception as e:
        logger.error("Failed to fetch balance", address=address, error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/disconnect/{address}")
async def disconnect_wallet(address: str):
    """Disconnect a wallet."""
    try:
        success = await wallet_service.disconnect_wallet(address)

        if not success:
            raise HTTPException(status_code=404, detail="Wallet not found")

        return {"success": True, "message": "Wallet disconnected"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Wallet disconnection failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/info/{address}")
async def get_wallet_info(address: str):
    """Get detailed wallet information."""
    try:
        info = await wallet_service.get_wallet_info(address)

        if not info:
            raise HTTPException(status_code=404, detail="Wallet not found")

        return info

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to fetch wallet info", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/update-balance/{address}")
async def update_token_balance(
    address: str,
    token_id: str = Body(...),
    new_balance: float = Body(...)
):
    """Update token balance for demo wallet."""
    try:
        success = await wallet_service.update_token_balance(
            address, token_id, new_balance
        )

        if not success:
            raise HTTPException(status_code=404, detail="Wallet or token not found")

        return {"success": True, "token_id": token_id, "new_balance": new_balance}

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to update balance", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
