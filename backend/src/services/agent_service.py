"""AI Agent service for managing autonomous trading agents."""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from enum import Enum
import uuid
import asyncio
import structlog

# Import LangGraph workflow
from src.agents.workflow import run_agent_workflow

logger = structlog.get_logger()


class AgentStatus(str, Enum):
    """Agent status enum."""
    STOPPED = "stopped"
    RUNNING = "running"
    PAUSED = "paused"


class StrategyType(str, Enum):
    """Strategy type enum."""
    DCA = "dca"
    GRID = "grid"
    ARBITRAGE = "arbitrage"
    YIELD_OPTIMIZER = "yield_optimizer"


class AgentService:
    """Service for managing AI trading agents."""

    def __init__(self):
        # In-memory storage for agents
        self._agents: Dict[str, Dict] = {}  # credential_id -> agent_data
        self._agent_history: Dict[str, List[Dict]] = {}  # agent_id -> trade_history
        self._agent_workflows: Dict[str, Dict] = {}  # agent_id -> workflow_state

    async def create_agent(
        self,
        credential_id: str,
        agent_purpose: str,
        strategy: StrategyType,
        config: Dict
    ) -> Dict:
        """
        Create a new AI agent.

        Args:
            credential_id: Unique credential ID
            agent_purpose: Purpose/description of the agent
            strategy: Trading strategy type
            config: Strategy configuration

        Returns:
            Agent data
        """
        agent_id = str(uuid.uuid4())

        agent = {
            "agent_id": agent_id,
            "credential_id": credential_id,
            "agent_purpose": agent_purpose,
            "strategy": strategy.value,
            "config": config,
            "status": AgentStatus.STOPPED.value,
            "created_at": datetime.utcnow().isoformat(),
            "started_at": None,
            "stopped_at": None,
            "trades_executed": 0,
            "total_pnl": 0.0,
            "pnl_percent": 0.0,
            "uptime_hours": 0,
            "last_trade_time": None,
            "current_position": None,
            "statistics": {
                "win_rate": 0.0,
                "avg_profit_per_trade": 0.0,
                "max_drawdown": 0.0,
                "sharpe_ratio": 0.0
            }
        }

        self._agents[credential_id] = agent
        self._agent_history[agent_id] = []

        logger.info(
            "Agent created",
            agent_id=agent_id,
            strategy=strategy.value,
            purpose=agent_purpose
        )

        return agent

    async def start_agent(self, credential_id: str) -> Optional[Dict]:
        """Start an agent."""
        if credential_id not in self._agents:
            return None

        agent = self._agents[credential_id]
        agent["status"] = AgentStatus.RUNNING.value
        agent["started_at"] = datetime.utcnow().isoformat()

        logger.info("Agent started", credential_id=credential_id)

        # Start background simulation
        asyncio.create_task(self._simulate_agent_trading(credential_id))

        return agent

    async def pause_agent(self, credential_id: str) -> Optional[Dict]:
        """Pause an agent."""
        if credential_id not in self._agents:
            return None

        agent = self._agents[credential_id]
        agent["status"] = AgentStatus.PAUSED.value

        logger.info("Agent paused", credential_id=credential_id)

        return agent

    async def stop_agent(self, credential_id: str) -> Optional[Dict]:
        """Stop an agent."""
        if credential_id not in self._agents:
            return None

        agent = self._agents[credential_id]
        agent["status"] = AgentStatus.STOPPED.value
        agent["stopped_at"] = datetime.utcnow().isoformat()

        logger.info("Agent stopped", credential_id=credential_id)

        return agent

    async def get_agent(self, credential_id: str) -> Optional[Dict]:
        """Get agent by credential ID."""
        return self._agents.get(credential_id)

    async def get_all_agents(self) -> List[Dict]:
        """Get all agents."""
        return list(self._agents.values())

    async def get_agent_history(
        self,
        credential_id: str,
        limit: int = 100
    ) -> List[Dict]:
        """Get agent trade history."""
        agent = self._agents.get(credential_id)
        if not agent:
            return []

        agent_id = agent["agent_id"]
        history = self._agent_history.get(agent_id, [])

        return history[:limit]

    async def _simulate_agent_trading(self, credential_id: str):
        """Execute real agent trading using LangGraph workflow."""
        while True:
            try:
                agent = self._agents.get(credential_id)
                if not agent or agent["status"] != AgentStatus.RUNNING.value:
                    break

                # Execute trading cycle every 5-15 minutes
                # In production, this interval should be configurable per strategy
                await asyncio.sleep(300)  # 5 minutes for demo

                # Execute real LangGraph workflow
                await self._execute_langgraph_workflow(credential_id)

            except Exception as e:
                logger.error("Error in agent workflow", credential_id=credential_id, error=str(e))
                # Don't break - continue running unless agent is stopped
                await asyncio.sleep(60)  # Wait 1 minute before retrying

    async def _execute_langgraph_workflow(self, credential_id: str):
        """Execute real LangGraph workflow with 4 agents."""
        agent = self._agents.get(credential_id)
        if not agent:
            return

        agent_id = agent["agent_id"]
        strategy = agent["strategy"]
        config = agent["config"]

        try:
            logger.info(
                "Starting LangGraph workflow",
                credential_id=credential_id,
                strategy=strategy
            )

            # Prepare permissions (simplified - in production, get from credentials service)
            permissions = {
                "max_trade_size": config.get("max_trade_size", 1000),
                "allowed_protocols": ["xExchange", "JewelSwap", "Autoscale"],
                "max_slippage": config.get("max_slippage", 0.5),
                "allowed_tokens": config.get("tokens", [
                    "EGLD-000000", "USDC-c76f1f", "MEX-455c57"
                ])
            }

            # Run the complete LangGraph workflow
            workflow_result = await run_agent_workflow(
                user_id=credential_id,  # Use credential_id as user_id
                wallet_address=agent.get("wallet_address", "erd1..."),  # Get from credentials
                permission_id=credential_id,
                permissions=permissions,
                strategy=strategy,
                strategy_params=config
            )

            # Store workflow state
            self._agent_workflows[agent_id] = workflow_result

            # Process executed trades from workflow
            executed_trades = workflow_result.get("executed_trades", [])
            failed_trades = workflow_result.get("failed_trades", [])

            logger.info(
                "LangGraph workflow completed",
                credential_id=credential_id,
                executed_trades=len(executed_trades),
                failed_trades=len(failed_trades)
            )

            # Update agent stats based on real executed trades
            if executed_trades:
                for trade in executed_trades:
                    # Calculate PnL from trade
                    pnl = self._calculate_trade_pnl(trade, strategy)

                    # Update agent stats
                    agent["trades_executed"] += 1
                    agent["total_pnl"] += pnl
                    agent["last_trade_time"] = trade.get("executed_at", datetime.utcnow().isoformat())

                    # Create trade history entry
                    trade_entry = {
                        "timestamp": trade.get("executed_at", datetime.utcnow().isoformat()),
                        "type": trade.get("action", strategy),
                        "tx_hash": trade.get("tx_hash"),
                        "pnl": pnl,
                        "details": trade,
                        "agent_messages": workflow_result.get("messages", []),
                        "risk_score": trade.get("risk_score", 0.0)
                    }

                    # Store in history
                    self._agent_history[agent_id].insert(0, trade_entry)

                # Update aggregate stats
                agent["pnl_percent"] = (agent["total_pnl"] / 10000) * 100  # Assume $10k initial

                # Update uptime
                if agent["started_at"]:
                    started = datetime.fromisoformat(agent["started_at"])
                    uptime = (datetime.utcnow() - started).total_seconds() / 3600
                    agent["uptime_hours"] = round(uptime, 1)

                # Update win rate
                total_trades = agent["trades_executed"]
                if total_trades > 0:
                    winning_trades = sum(1 for entry in self._agent_history[agent_id] if entry.get("pnl", 0) > 0)
                    agent["statistics"]["win_rate"] = (winning_trades / total_trades) * 100
                    agent["statistics"]["avg_profit_per_trade"] = agent["total_pnl"] / total_trades

                logger.info(
                    "Agent stats updated",
                    credential_id=credential_id,
                    trades_executed=agent["trades_executed"],
                    total_pnl=agent["total_pnl"],
                    win_rate=agent["statistics"]["win_rate"]
                )

        except Exception as e:
            logger.error(
                "LangGraph workflow failed",
                credential_id=credential_id,
                error=str(e),
                strategy=strategy
            )
            # Store error in agent
            agent["last_error"] = {
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e)
            }

    def _calculate_trade_pnl(self, trade: Dict, strategy: str) -> float:
        """Calculate PnL from a trade based on strategy."""
        # For swaps and arbitrage: actual_output - expected_output
        if trade.get("action") in ["swap", "arbitrage"]:
            expected = trade.get("expected_output", 0)
            actual = trade.get("actual_output", expected)
            # Estimate PnL as difference in value
            amount = trade.get("amount", 100)
            pnl = (actual - expected) * amount * 0.01  # Simplified calculation
            return round(pnl, 2)

        # For liquidity: estimate from APY
        elif trade.get("action") == "add_liquidity":
            amount = trade.get("amount_a", 0) + trade.get("amount_b", 0)
            apy = trade.get("estimated_apy", 10)
            # Daily return estimate
            daily_return = (amount * (apy / 100)) / 365
            return round(daily_return, 2)

        # Default: estimate based on strategy
        else:
            if strategy == StrategyType.DCA.value:
                return round(trade.get("amount", 100) * 0.02, 2)  # 2% avg
            elif strategy == StrategyType.GRID.value:
                return round(trade.get("amount", 100) * 0.01, 2)  # 1% per grid
            elif strategy == StrategyType.ARBITRAGE.value:
                profit_pct = trade.get("profit_percent", 1.5)
                return round(trade.get("amount", 100) * (profit_pct / 100), 2)
            else:  # yield_optimizer
                return round(trade.get("amount", 100) * 0.03, 2)  # 3% avg

    async def get_agent_workflow_state(self, credential_id: str) -> Optional[Dict]:
        """Get the latest LangGraph workflow state for an agent."""
        agent = self._agents.get(credential_id)
        if not agent:
            return None

        agent_id = agent["agent_id"]
        return self._agent_workflows.get(agent_id)

    async def get_available_strategies(self) -> List[Dict]:
        """Get available trading strategies."""
        return [
            {
                "id": "dca",
                "name": "DCA (Dollar-Cost Averaging)",
                "description": "Scheduled buys to reduce volatility risk",
                "risk": "Low",
                "complexity": "Simple",
                "best_for": "Long-term accumulation, reducing timing risk",
                "config_schema": {
                    "token": "string",
                    "quote_token": "string",
                    "amount_per_buy": "number",
                    "interval_hours": "number"
                }
            },
            {
                "id": "grid",
                "name": "Grid Trading",
                "description": "Multi-level buy/sell orders",
                "risk": "Medium",
                "complexity": "Moderate",
                "best_for": "Ranging markets, consistent profits",
                "config_schema": {
                    "token": "string",
                    "quote_token": "string",
                    "total_investment": "number",
                    "grid_levels": "number",
                    "price_range_percent": "number"
                }
            },
            {
                "id": "arbitrage",
                "name": "Arbitrage",
                "description": "Cross-DEX and single-DEX arbitrage",
                "risk": "Medium-High",
                "complexity": "Complex",
                "best_for": "Price discrepancies, 1-3% profit per trade",
                "config_schema": {
                    "tokens": "array",
                    "min_profit_percent": "number"
                }
            },
            {
                "id": "yield_optimizer",
                "name": "Yield Optimizer",
                "description": "Auto-select highest APY pools",
                "risk": "Medium",
                "complexity": "Moderate",
                "best_for": "Maximizing APY (10-45%), liquidity provision",
                "config_schema": {
                    "min_apy": "number",
                    "max_impermanent_loss": "number"
                }
            }
        ]


# Global instance
agent_service = AgentService()
