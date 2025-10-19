"""API routes package."""
from .permissions import router as permissions_router
from .agents import router as agents_router
from .portfolio import router as portfolio_router
from .market import router as market_router
from .transactions import router as transactions_router
from .xexchange import router as xexchange_router
from .wallet import router as wallet_router
from .demo_transactions import router as demo_transactions_router
from .performance import router as performance_router
from .demo_agents import router as demo_agents_router

__all__ = [
    "permissions_router",
    "agents_router",
    "portfolio_router",
    "market_router",
    "transactions_router",
    "xexchange_router",
    "wallet_router",
    "demo_transactions_router",
    "performance_router",
    "demo_agents_router",
]
