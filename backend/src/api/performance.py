"""Performance monitoring API endpoints."""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict
import structlog

from src.services.performance_service import performance_service

logger = structlog.get_logger()

router = APIRouter()


@router.get("/metrics/current")
async def get_current_metrics():
    """
    Get current performance metrics.

    Returns real-time performance data including:
    - API latency
    - Transaction speed
    - Success rate
    - Active connections
    - System resources
    """
    try:
        metrics = await performance_service.get_current_metrics()
        return metrics

    except Exception as e:
        logger.error("Failed to fetch current metrics", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/history")
async def get_metrics_history(
    minutes: int = Query(60, ge=1, le=1440),
    interval: str = Query("1m", regex="^(1m|5m|15m|1h)$")
):
    """
    Get historical performance metrics.

    Args:
        minutes: Number of minutes of history (1-1440)
        interval: Aggregation interval (1m, 5m, 15m, 1h)

    Returns:
        List of metric snapshots over time
    """
    try:
        history = await performance_service.get_metrics_history(
            minutes=minutes,
            interval=interval
        )

        return {
            "interval": interval,
            "minutes": minutes,
            "count": len(history),
            "metrics": history
        }

    except Exception as e:
        logger.error("Failed to fetch metrics history", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/system")
async def get_system_stats():
    """
    Get overall system statistics.

    Returns aggregated performance statistics including:
    - Uptime
    - Average latency
    - Average success rate
    - Total requests handled
    """
    try:
        stats = await performance_service.get_system_stats()
        return stats

    except Exception as e:
        logger.error("Failed to fetch system stats", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health/latency")
async def measure_latency():
    """
    Measure actual API latency.

    This endpoint measures the round-trip time for a simple request.
    """
    try:
        latency = await performance_service.measure_api_latency()

        return {
            "latency_ms": latency,
            "status": "healthy" if latency < 200 else "degraded"
        }

    except Exception as e:
        logger.error("Failed to measure latency", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/monitoring/start")
async def start_monitoring():
    """Start performance monitoring."""
    try:
        await performance_service.start_monitoring()

        return {
            "success": True,
            "message": "Performance monitoring started"
        }

    except Exception as e:
        logger.error("Failed to start monitoring", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/monitoring/stop")
async def stop_monitoring():
    """Stop performance monitoring."""
    try:
        await performance_service.stop_monitoring()

        return {
            "success": True,
            "message": "Performance monitoring stopped"
        }

    except Exception as e:
        logger.error("Failed to stop monitoring", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
