"""Demo transaction API endpoints."""
from fastapi import APIRouter, HTTPException, Query, Body
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import structlog

from src.services.transaction_service import (
    transaction_service,
    TransactionType,
    TransactionStatus
)

logger = structlog.get_logger()

router = APIRouter()


class CreateTransactionRequest(BaseModel):
    """Request model for creating a transaction."""
    wallet_address: str
    tx_type: str  # swap, add_liquidity, remove_liquidity
    from_token: str
    to_token: str
    from_amount: float
    to_amount: float


class ConfirmTradeRequest(BaseModel):
    """Request model for confirming a trade."""
    wallet_address: str
    from_token: str
    to_token: str
    from_amount: float
    to_amount: float
    exchange_rate: float
    price_impact: float
    slippage: float


@router.post("/create")
async def create_transaction(request: CreateTransactionRequest):
    """
    Create a new demo transaction.

    This creates a transaction record and simulates blockchain submission.
    """
    try:
        # Validate transaction type
        try:
            tx_type = TransactionType(request.tx_type)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid transaction type: {request.tx_type}"
            )

        # Create transaction with pending status
        transaction = await transaction_service.create_transaction(
            wallet_address=request.wallet_address,
            tx_type=tx_type,
            from_token=request.from_token,
            to_token=request.to_token,
            from_amount=request.from_amount,
            to_amount=request.to_amount,
            status=TransactionStatus.PENDING
        )

        # Simulate transaction confirmation after 3 seconds
        import asyncio
        asyncio.create_task(
            transaction_service.simulate_transaction_confirmation(
                transaction["tx_hash"]
            )
        )

        return transaction

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to create transaction", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/confirm-trade")
async def confirm_trade(request: ConfirmTradeRequest):
    """
    Confirm and execute a trade.

    This endpoint simulates trade execution and returns the transaction.
    """
    try:
        # Create swap transaction
        transaction = await transaction_service.create_transaction(
            wallet_address=request.wallet_address,
            tx_type=TransactionType.SWAP,
            from_token=request.from_token,
            to_token=request.to_token,
            from_amount=request.from_amount,
            to_amount=request.to_amount,
            status=TransactionStatus.PENDING
        )

        # Simulate immediate confirmation (for demo)
        import asyncio
        asyncio.create_task(
            transaction_service.simulate_transaction_confirmation(
                transaction["tx_hash"],
                delay=2  # 2 second delay
            )
        )

        return {
            "success": True,
            "transaction": transaction,
            "message": "Trade submitted successfully"
        }

    except Exception as e:
        logger.error("Trade confirmation failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{wallet_address}")
async def get_transaction_history(
    wallet_address: str,
    limit: int = Query(50, ge=1, le=200),
    tx_type: Optional[str] = None
):
    """
    Get transaction history for a wallet.

    Args:
        wallet_address: Wallet address
        limit: Maximum number of transactions to return
        tx_type: Optional filter by transaction type
    """
    try:
        # Parse transaction type if provided
        filter_type = None
        if tx_type:
            try:
                filter_type = TransactionType(tx_type)
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid transaction type: {tx_type}"
                )

        transactions = await transaction_service.get_transaction_history(
            wallet_address=wallet_address,
            limit=limit,
            tx_type=filter_type
        )

        return {
            "wallet_address": wallet_address,
            "count": len(transactions),
            "transactions": transactions
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to fetch transaction history", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/details/{tx_hash}")
async def get_transaction(tx_hash: str):
    """Get transaction details by hash."""
    try:
        transaction = await transaction_service.get_transaction(tx_hash)

        if not transaction:
            raise HTTPException(status_code=404, detail="Transaction not found")

        return transaction

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to fetch transaction", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/{wallet_address}")
async def get_transaction_stats(wallet_address: str):
    """Get transaction statistics for a wallet."""
    try:
        stats = await transaction_service.get_transaction_stats(wallet_address)
        return stats

    except Exception as e:
        logger.error("Failed to fetch transaction stats", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-demo/{wallet_address}")
async def generate_demo_transactions(
    wallet_address: str,
    count: int = Body(10, ge=1, le=50)
):
    """
    Generate demo transaction history for testing.

    This creates fake historical transactions for demo/testing purposes.
    """
    try:
        await transaction_service.generate_demo_transactions(
            wallet_address, count
        )

        transactions = await transaction_service.get_transaction_history(
            wallet_address, limit=count
        )

        return {
            "success": True,
            "wallet_address": wallet_address,
            "generated": len(transactions),
            "transactions": transactions
        }

    except Exception as e:
        logger.error("Failed to generate demo transactions", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
