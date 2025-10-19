'use client';

import React from 'react';
import { useAgentWebSocket } from '@/hooks/useAgentWebSocket';
import { AgentCard } from './AgentCard';
import { MarketConditionsPanel } from './MarketConditionsPanel';
import { AgentCommunicationLog } from './AgentCommunicationLog';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Activity, Wifi, WifiOff } from 'lucide-react';

interface MultiAgentDashboardProps {
  credentialId: string | null;
}

export function MultiAgentDashboard({ credentialId }: MultiAgentDashboardProps) {
  const {
    isConnected,
    connectionError,
    agentActivities,
    agentMetrics,
    marketConditions,
    communicationLog,
  } = useAgentWebSocket(credentialId);

  if (!credentialId) {
    return (
      <Card className="p-8">
        <div className="text-center">
          <Activity className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-gray-900 mb-2">
            No Agent Connected
          </h3>
          <p className="text-sm text-gray-600">
            Connect your wallet and start an agent to see live multi-agent coordination
          </p>
        </div>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      {/* Connection Status Banner */}
      <div className={`rounded-lg p-4 border-2 transition-all duration-300 ${
        isConnected
          ? 'bg-gradient-to-r from-green-50 to-emerald-50 border-green-300'
          : connectionError
          ? 'bg-gradient-to-r from-red-50 to-rose-50 border-red-300'
          : 'bg-gradient-to-r from-yellow-50 to-amber-50 border-yellow-300'
      }`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            {isConnected ? (
              <div className="relative">
                <Wifi className="h-5 w-5 text-green-600" />
                <div className="absolute -top-1 -right-1 w-2 h-2 bg-green-500 rounded-full animate-pulse" />
              </div>
            ) : (
              <WifiOff className="h-5 w-5 text-red-600" />
            )}
            <div>
              <p className={`text-sm font-semibold ${
                isConnected ? 'text-green-900' : 'text-red-900'
              }`}>
                {isConnected ? 'Live Agent Stream Active' : 'Connection Lost'}
              </p>
              <p className={`text-xs ${
                isConnected ? 'text-green-700' : 'text-red-700'
              }`}>
                {isConnected
                  ? 'Receiving real-time updates from all agents'
                  : connectionError || 'Attempting to reconnect...'}
              </p>
            </div>
          </div>
          {isConnected && (
            <div className="flex items-center gap-2">
              <div className="flex gap-1">
                {[0, 1, 2].map((i) => (
                  <div
                    key={i}
                    className="w-1 bg-green-500 rounded-full animate-pulse"
                    style={{
                      height: '12px',
                      animationDelay: `${i * 150}ms`,
                    }}
                  />
                ))}
              </div>
              <span className="text-xs font-medium text-green-700 bg-green-100 px-2 py-1 rounded-full">
                Real-Time
              </span>
            </div>
          )}
        </div>
      </div>

      {/* Market Conditions Panel */}
      {marketConditions && (
        <MarketConditionsPanel conditions={marketConditions} />
      )}

      {/* Agent Cards Grid */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-bold text-gray-900">Agent Status</h2>
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
            <span className="text-sm text-gray-600">
              {agentActivities.size} agents active
            </span>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <AgentCard
            agentType="market_analyzer"
            activity={agentActivities.get('market_analyzer')}
            metrics={agentMetrics.get('market_analyzer')}
            isConnected={isConnected}
          />
          <AgentCard
            agentType="risk_manager"
            activity={agentActivities.get('risk_manager')}
            metrics={agentMetrics.get('risk_manager')}
            isConnected={isConnected}
          />
          <AgentCard
            agentType="strategy_selector"
            activity={agentActivities.get('strategy_selector')}
            metrics={agentMetrics.get('strategy_selector')}
            isConnected={isConnected}
          />
          <AgentCard
            agentType="execution_agent"
            activity={agentActivities.get('execution_agent')}
            metrics={agentMetrics.get('execution_agent')}
            isConnected={isConnected}
          />
        </div>
      </div>

      {/* Communication Log */}
      {communicationLog.length > 0 && (
        <AgentCommunicationLog log={communicationLog} />
      )}
    </div>
  );
}
