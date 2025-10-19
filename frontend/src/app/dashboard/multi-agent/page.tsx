'use client';

import React, { useState } from 'react';
import { MultiAgentDashboard } from '@/components/agent/MultiAgentDashboard';
import { ForceTrade } from '@/components/agent/ForceTrade';
import { StrategySelector } from '@/components/agent/StrategySelector';
import { AgentConfiguration } from '@/components/agent/AgentConfiguration';
import { ThresholdStatus } from '@/components/agent/ThresholdStatus';
import { useAgentWebSocket } from '@/hooks/useAgentWebSocket';
import { Card } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Brain, Zap, Target, Activity, TrendingUp, Settings } from 'lucide-react';

export default function MultiAgentPage() {
  // In production, get this from wallet context or auth
  const [credentialId] = useState<string | null>('demo-credential-123');

  const {
    strategyUpdate,
    marketConditions,
    tradeEvents,
    isConnected,
  } = useAgentWebSocket(credentialId);

  const handleTradeExecuted = (result: any) => {
    console.log('Trade executed:', result);
    // Handle trade result (show notification, update UI, etc.)
  };

  const handleStrategyChange = (strategy: string) => {
    console.log('Strategy changed to:', strategy);
    // Handle strategy change
  };

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 flex items-center gap-3">
            <Brain className="h-8 w-8 text-purple-600" />
            Multi-Agent Trading Dashboard
          </h1>
          <p className="text-gray-600 mt-1">
            Real-time coordination between AI trading agents
          </p>
        </div>
        <div className="flex items-center gap-3">
          <div className={`flex items-center gap-2 px-3 py-2 rounded-lg ${
            isConnected
              ? 'bg-green-100 text-green-700'
              : 'bg-red-100 text-red-700'
          }`}>
            <div className={`w-2 h-2 rounded-full ${
              isConnected ? 'bg-green-500 animate-pulse' : 'bg-red-500'
            }`} />
            <span className="text-sm font-medium">
              {isConnected ? 'Live' : 'Disconnected'}
            </span>
          </div>
        </div>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="p-4 bg-gradient-to-br from-blue-50 to-blue-100 border-blue-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-blue-700 font-medium">Active Agents</p>
              <p className="text-2xl font-bold text-blue-900">4</p>
            </div>
            <Activity className="h-8 w-8 text-blue-600 opacity-50" />
          </div>
        </Card>

        <Card className="p-4 bg-gradient-to-br from-purple-50 to-purple-100 border-purple-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-purple-700 font-medium">Current Strategy</p>
              <p className="text-lg font-bold text-purple-900 capitalize">
                {strategyUpdate?.current_strategy || 'Balanced'}
              </p>
            </div>
            <Target className="h-8 w-8 text-purple-600 opacity-50" />
          </div>
        </Card>

        <Card className="p-4 bg-gradient-to-br from-green-50 to-green-100 border-green-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-green-700 font-medium">Trades Today</p>
              <p className="text-2xl font-bold text-green-900">
                {tradeEvents.length}
              </p>
            </div>
            <TrendingUp className="h-8 w-8 text-green-600 opacity-50" />
          </div>
        </Card>

        <Card className="p-4 bg-gradient-to-br from-orange-50 to-orange-100 border-orange-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-orange-700 font-medium">AI Confidence</p>
              <p className="text-2xl font-bold text-orange-900">
                {strategyUpdate?.ai_confidence
                  ? `${(strategyUpdate.ai_confidence * 100).toFixed(0)}%`
                  : '85%'}
              </p>
            </div>
            <Brain className="h-8 w-8 text-orange-600 opacity-50" />
          </div>
        </Card>
      </div>

      {/* Main Content Tabs */}
      <Tabs defaultValue="agents" className="space-y-4">
        <TabsList className="grid w-full grid-cols-4 max-w-2xl">
          <TabsTrigger value="agents" className="flex items-center gap-2">
            <Brain className="h-4 w-4" />
            Agents
          </TabsTrigger>
          <TabsTrigger value="config" className="flex items-center gap-2">
            <Settings className="h-4 w-4" />
            Configuration
          </TabsTrigger>
          <TabsTrigger value="strategy" className="flex items-center gap-2">
            <Target className="h-4 w-4" />
            Strategy
          </TabsTrigger>
          <TabsTrigger value="trade" className="flex items-center gap-2">
            <Zap className="h-4 w-4" />
            Force Trade
          </TabsTrigger>
        </TabsList>

        <TabsContent value="agents" className="space-y-6">
          <MultiAgentDashboard credentialId={credentialId} />
        </TabsContent>

        <TabsContent value="config" className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <AgentConfiguration
              credentialId={credentialId}
              onConfigSaved={(config) => {
                console.log('Configuration saved:', config);
                // Show success notification
              }}
            />

            <ThresholdStatus
              thresholds={{
                tradeSize: {
                  current: 450,
                  limit: 1000,
                  unit: 'USDC',
                  label: 'Current Trade Size'
                },
                dailyVolume: {
                  current: 6500,
                  limit: 10000,
                  unit: 'USDC',
                  label: 'Today\'s Volume'
                },
                slippage: {
                  current: 0.8,
                  limit: 1.0,
                  unit: '%',
                  label: 'Average Slippage'
                },
                stopLoss: {
                  current: 2,
                  limit: 5,
                  unit: 'triggers',
                  label: 'Stop Losses Today'
                }
              }}
            />
          </div>
        </TabsContent>

        <TabsContent value="strategy" className="space-y-6">
          <StrategySelector
            credentialId={credentialId}
            currentStrategy={strategyUpdate ?? undefined}
            marketConditions={marketConditions ?? undefined}
            onStrategyChange={handleStrategyChange}
          />
        </TabsContent>

        <TabsContent value="trade" className="space-y-6">
          <Card className="p-6">
            <div className="max-w-md mx-auto space-y-6">
              <div className="text-center">
                <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-yellow-400 to-orange-500 rounded-full mb-4">
                  <Zap className="h-8 w-8 text-white" />
                </div>
                <h2 className="text-2xl font-bold text-gray-900 mb-2">
                  Manual Trade Execution
                </h2>
                <p className="text-gray-600 mb-6">
                  Override AI agents and execute trades manually. Use with caution.
                </p>
              </div>

              <ForceTrade
                credentialId={credentialId}
                onTradeExecuted={handleTradeExecuted}
              />

              <div className="bg-amber-50 border border-amber-200 rounded-lg p-4">
                <p className="text-xs text-amber-800 text-center">
                  <strong>Note:</strong> Manual trades bypass all AI agent analysis,
                  risk management, and strategy optimization. Only use this feature
                  when you have specific trading insights or testing scenarios.
                </p>
              </div>
            </div>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Demo Instructions */}
      {!credentialId && (
        <Card className="p-6 bg-blue-50 border-blue-200">
          <h3 className="text-lg font-semibold text-blue-900 mb-2">
            Getting Started
          </h3>
          <ol className="list-decimal list-inside space-y-2 text-sm text-blue-800">
            <li>Connect your MultiversX wallet</li>
            <li>The system will automatically initialize 4 AI agents</li>
            <li>Agents will start analyzing market conditions in real-time</li>
            <li>Watch agents communicate and make trading decisions</li>
            <li>Override with manual trades when needed</li>
          </ol>
        </Card>
      )}
    </div>
  );
}
