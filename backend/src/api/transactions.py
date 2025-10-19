"""Transaction history API endpoints - placeholder."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_transactions():
    """Get transaction history."""
    return {"message": "Transactions endpoint - to be implemented"}
