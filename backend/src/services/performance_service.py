"""Performance monitoring service for demo metrics."""
from typing import Dict, List
from datetime import datetime, timedelta
import random
import asyncio
import structlog

logger = structlog.get_logger()


class PerformanceService:
    """Service for tracking performance metrics."""

    def __init__(self):
        # In-memory metrics storage
        self._metrics_history: List[Dict] = []
        self._current_metrics: Dict = {}
        self._is_monitoring = False

    async def start_monitoring(self):
        """Start performance monitoring."""
        if self._is_monitoring:
            return

        self._is_monitoring = True
        logger.info("Performance monitoring started")

        # Start background task to collect metrics
        asyncio.create_task(self._collect_metrics_loop())

    async def stop_monitoring(self):
        """Stop performance monitoring."""
        self._is_monitoring = False
        logger.info("Performance monitoring stopped")

    async def _collect_metrics_loop(self):
        """Background task to collect metrics periodically."""
        while self._is_monitoring:
            try:
                await self._collect_metrics()
                await asyncio.sleep(5)  # Collect every 5 seconds
            except Exception as e:
                logger.error("Error collecting metrics", error=str(e))
                await asyncio.sleep(5)

    async def _collect_metrics(self):
        """Collect current performance metrics."""
        # Simulate realistic metrics
        metrics = {
            "timestamp": datetime.utcnow().isoformat(),
            "api_latency_ms": round(random.uniform(10, 150), 2),
            "transaction_speed": round(random.uniform(50, 150), 2),
            "success_rate": round(random.uniform(95, 100), 2),
            "active_connections": random.randint(1, 15),
            "requests_per_second": round(random.uniform(10, 50), 2),
            "error_rate": round(random.uniform(0, 5), 2),
            "memory_usage_mb": round(random.uniform(100, 500), 2),
            "cpu_usage_percent": round(random.uniform(10, 60), 2)
        }

        self._current_metrics = metrics
        self._metrics_history.append(metrics)

        # Keep only last 1000 entries
        if len(self._metrics_history) > 1000:
            self._metrics_history = self._metrics_history[-1000:]

    async def get_current_metrics(self) -> Dict:
        """Get current performance metrics."""
        if not self._current_metrics:
            await self._collect_metrics()

        return self._current_metrics

    async def get_metrics_history(
        self,
        minutes: int = 60,
        interval: str = "1m"
    ) -> List[Dict]:
        """
        Get historical metrics.

        Args:
            minutes: Number of minutes of history to return
            interval: Aggregation interval (1m, 5m, 15m, 1h)
        """
        if not self._metrics_history:
            return []

        # For demo, return last N entries based on minutes
        entries_per_minute = 12  # 5-second intervals
        max_entries = minutes * entries_per_minute

        return self._metrics_history[-max_entries:]

    async def get_system_stats(self) -> Dict:
        """Get overall system statistics."""
        if not self._metrics_history:
            return {
                "uptime_seconds": 0,
                "avg_latency_ms": 0,
                "avg_success_rate": 0,
                "total_requests": 0
            }

        # Calculate averages
        total_metrics = len(self._metrics_history)
        avg_latency = sum(m["api_latency_ms"] for m in self._metrics_history) / total_metrics
        avg_success = sum(m["success_rate"] for m in self._metrics_history) / total_metrics

        return {
            "uptime_seconds": total_metrics * 5,  # 5-second intervals
            "avg_latency_ms": round(avg_latency, 2),
            "avg_success_rate": round(avg_success, 2),
            "total_requests": total_metrics * 10,  # Approximate
            "avg_connections": sum(m["active_connections"] for m in self._metrics_history) / total_metrics
        }

    async def measure_api_latency(self) -> float:
        """Measure actual API latency (for health checks)."""
        start = datetime.utcnow()
        # Simulate some processing
        await asyncio.sleep(0.01)
        end = datetime.utcnow()

        latency_ms = (end - start).total_seconds() * 1000
        return round(latency_ms, 2)

    async def record_transaction(
        self,
        success: bool,
        duration_ms: float
    ):
        """Record a transaction for metrics."""
        # Update success rate
        if self._current_metrics:
            current_rate = self._current_metrics.get("success_rate", 100)
            # Weighted average
            new_rate = (current_rate * 0.95) + (100 if success else 0) * 0.05
            self._current_metrics["success_rate"] = round(new_rate, 2)


# Global instance
performance_service = PerformanceService()
