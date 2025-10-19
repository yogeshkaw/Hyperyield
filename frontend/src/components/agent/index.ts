/**
 * Multi-Agent Trading Dashboard Components
 *
 * Export all agent-related components for easy importing
 */

export { AgentCard } from './AgentCard';
export { MultiAgentDashboard } from './MultiAgentDashboard';
export { ForceTrade } from './ForceTrade';
export { StrategySelector } from './StrategySelector';
export { MarketConditionsPanel } from './MarketConditionsPanel';
export { AgentCommunicationLog } from './AgentCommunicationLog';

// Re-export hooks
export { useAgentWebSocket, useAgentMonitor } from '@/hooks/useAgentWebSocket';

// Re-export types
export type {
  AgentType,
  AgentState,
  AgentActivity,
  AgentMetrics,
  MarketCondition,
  StrategyUpdate,
  TradeEvent,
} from '@/hooks/useAgentWebSocket';
