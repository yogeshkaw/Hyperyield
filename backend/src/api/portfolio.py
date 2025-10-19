"""Portfolio API endpoints - placeholder."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_portfolio():
    """Get user portfolio."""
    return {"message": "Portfolio endpoint - to be implemented"}


@router.get("/analytics/performance")
async def get_performance_analytics():
    """Get performance analytics."""
    return {"message": "Performance analytics endpoint - to be implemented"}
