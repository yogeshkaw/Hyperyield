'use client';

import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { cn } from '@/lib/utils';
import { Bot, Brain, TrendingUp, Zap, AlertTriangle, Clock, Activity } from 'lucide-react';
import { AgentActivity, AgentMetrics, AgentState, AgentType } from '@/hooks/useAgentWebSocket';

interface AgentCardProps {
  agentType: AgentType;
  activity?: AgentActivity;
  metrics?: AgentMetrics;
  isConnected: boolean;
}

const agentConfig = {
  market_analyzer: {
    name: 'Market Analyzer',
    icon: TrendingUp,
    color: 'blue',
    description: 'Monitors market conditions and identifies opportunities',
  },
  risk_manager: {
    name: 'Risk Manager',
    icon: AlertTriangle,
    color: 'orange',
    description: 'Evaluates and manages trading risks',
  },
  strategy_selector: {
    name: 'Strategy Selector',
    icon: Brain,
    color: 'purple',
    description: 'Selects optimal trading strategy based on conditions',
  },
  execution_agent: {
    name: 'Execution Agent',
    icon: Zap,
    color: 'green',
    description: 'Executes trades and manages positions',
  },
};

const stateConfig = {
  idle: {
    label: 'Idle',
    color: 'text-gray-500 bg-gray-100',
    pulseColor: 'bg-gray-400',
  },
  thinking: {
    label: 'Thinking',
    color: 'text-blue-600 bg-blue-100',
    pulseColor: 'bg-blue-500',
  },
  analyzing: {
    label: 'Analyzing',
    color: 'text-purple-600 bg-purple-100',
    pulseColor: 'bg-purple-500',
  },
  executing: {
    label: 'Executing',
    color: 'text-green-600 bg-green-100',
    pulseColor: 'bg-green-500',
  },
  error: {
    label: 'Error',
    color: 'text-red-600 bg-red-100',
    pulseColor: 'bg-red-500',
  },
};

export function AgentCard({ agentType, activity, metrics, isConnected }: AgentCardProps) {
  const config = agentConfig[agentType];
  const state = activity?.state || 'idle';
  const stateStyle = stateConfig[state];
  const Icon = config.icon;

  const getTimeSince = (timestamp?: string) => {
    if (!timestamp) return 'Never';
    const diff = Date.now() - new Date(timestamp).getTime();
    const seconds = Math.floor(diff / 1000);
    const minutes = Math.floor(seconds / 60);
    const hours = Math.floor(minutes / 60);

    if (hours > 0) return `${hours}h ago`;
    if (minutes > 0) return `${minutes}m ago`;
    return `${seconds}s ago`;
  };

  return (
    <Card className={cn(
      "relative overflow-hidden transition-all duration-300",
      !isConnected && "opacity-60",
      state !== 'idle' && "shadow-lg ring-2 ring-offset-2",
      state === 'thinking' && "ring-blue-300",
      state === 'analyzing' && "ring-purple-300",
      state === 'executing' && "ring-green-300",
      state === 'error' && "ring-red-300"
    )}>
      {/* Animated background gradient for active states */}
      {state !== 'idle' && (
        <div className={cn(
          "absolute inset-0 opacity-5",
          state === 'thinking' && "bg-gradient-to-br from-blue-400 to-blue-600 animate-pulse",
          state === 'analyzing' && "bg-gradient-to-br from-purple-400 to-purple-600 animate-pulse",
          state === 'executing' && "bg-gradient-to-br from-green-400 to-green-600 animate-pulse",
          state === 'error' && "bg-gradient-to-br from-red-400 to-red-600 animate-pulse"
        )} />
      )}

      <CardHeader className="relative pb-3">
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-3">
            <div className={cn(
              "p-3 rounded-xl transition-all duration-300",
              config.color === 'blue' && "bg-blue-100",
              config.color === 'orange' && "bg-orange-100",
              config.color === 'purple' && "bg-purple-100",
              config.color === 'green' && "bg-green-100",
              state !== 'idle' && "shadow-md scale-110"
            )}>
              <Icon className={cn(
                "h-6 w-6 transition-all duration-300",
                config.color === 'blue' && "text-blue-600",
                config.color === 'orange' && "text-orange-600",
                config.color === 'purple' && "text-purple-600",
                config.color === 'green' && "text-green-600",
                state !== 'idle' && "animate-pulse"
              )} />
            </div>
            <div>
              <CardTitle className="text-lg font-bold">{config.name}</CardTitle>
              <p className="text-xs text-muted-foreground mt-0.5">
                {config.description}
              </p>
            </div>
          </div>

          {/* Status indicator */}
          <div className="flex items-center gap-2">
            <div className={cn(
              "w-2 h-2 rounded-full transition-all duration-300",
              stateStyle.pulseColor,
              state !== 'idle' && "animate-pulse"
            )} />
            <span className={cn(
              "text-xs font-semibold px-2 py-1 rounded-full",
              stateStyle.color
            )}>
              {stateStyle.label}
            </span>
          </div>
        </div>
      </CardHeader>

      <CardContent className="relative space-y-4">
        {/* Thinking bubble */}
        {activity?.thinking && (
          <div className="relative">
            <div className={cn(
              "p-3 rounded-lg border-l-4 transition-all duration-300",
              state === 'thinking' && "bg-blue-50 border-blue-400",
              state === 'analyzing' && "bg-purple-50 border-purple-400",
              state === 'executing' && "bg-green-50 border-green-400"
            )}>
              <div className="flex items-start gap-2">
                <Brain className="h-4 w-4 mt-0.5 flex-shrink-0 text-gray-600" />
                <div className="flex-1 min-w-0">
                  <p className="text-xs font-medium text-gray-900 mb-1">Current Thinking</p>
                  <p className="text-sm text-gray-700 leading-relaxed">
                    {activity.thinking}
                  </p>
                </div>
              </div>
            </div>
            {/* Animated thinking dots */}
            {state === 'thinking' && (
              <div className="absolute -bottom-1 left-4 flex gap-1">
                <div className="w-1.5 h-1.5 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                <div className="w-1.5 h-1.5 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                <div className="w-1.5 h-1.5 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
              </div>
            )}
          </div>
        )}

        {/* Latest action */}
        {activity?.action && (
          <div className="bg-gray-50 p-3 rounded-lg">
            <div className="flex items-center gap-2 mb-2">
              <Activity className="h-3.5 w-3.5 text-gray-600" />
              <p className="text-xs font-medium text-gray-900">Latest Action</p>
              <span className="text-xs text-gray-500 ml-auto">
                {getTimeSince(activity.timestamp)}
              </span>
            </div>
            <p className="text-sm text-gray-700">{activity.action}</p>
          </div>
        )}

        {/* Performance metrics */}
        {metrics && (
          <div className="grid grid-cols-2 gap-3">
            <div className="bg-gradient-to-br from-green-50 to-green-100 p-3 rounded-lg border border-green-200">
              <p className="text-xs text-green-700 font-medium mb-1">Success Rate</p>
              <p className="text-xl font-bold text-green-900">
                {metrics.success_rate.toFixed(1)}%
              </p>
            </div>
            <div className="bg-gradient-to-br from-blue-50 to-blue-100 p-3 rounded-lg border border-blue-200">
              <p className="text-xs text-blue-700 font-medium mb-1">Avg Time</p>
              <p className="text-xl font-bold text-blue-900">
                {metrics.avg_execution_time.toFixed(1)}s
              </p>
            </div>
            <div className="bg-gradient-to-br from-purple-50 to-purple-100 p-3 rounded-lg border border-purple-200">
              <p className="text-xs text-purple-700 font-medium mb-1">Total Actions</p>
              <p className="text-xl font-bold text-purple-900">
                {metrics.total_actions}
              </p>
            </div>
            <div className="bg-gradient-to-br from-orange-50 to-orange-100 p-3 rounded-lg border border-orange-200">
              <p className="text-xs text-orange-700 font-medium mb-1">Errors</p>
              <p className="text-xl font-bold text-orange-900">
                {metrics.errors}
              </p>
            </div>
          </div>
        )}

        {/* Connection status */}
        {!isConnected && (
          <div className="flex items-center gap-2 text-xs text-amber-600 bg-amber-50 p-2 rounded">
            <Clock className="h-3.5 w-3.5" />
            <span>Reconnecting to agent stream...</span>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
