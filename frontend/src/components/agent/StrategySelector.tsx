'use client';

import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';
import {
  Brain,
  TrendingUp,
  Shield,
  Zap,
  Activity,
  Clock,
  Target,
  AlertCircle,
  Check,
  Sparkles,
} from 'lucide-react';
import { StrategyUpdate, MarketCondition } from '@/hooks/useAgentWebSocket';

interface StrategySelectorProps {
  credentialId: string | null;
  currentStrategy?: StrategyUpdate;
  marketConditions?: MarketCondition;
  onStrategyChange?: (strategy: string) => void;
}

const strategies = [
  {
    id: 'conservative',
    name: 'Conservative',
    icon: Shield,
    color: 'blue',
    description: 'Low risk, steady returns',
    characteristics: ['Risk: Low', 'Returns: 5-10%', 'Volatility: <15%'],
    bestFor: ['Bear markets', 'High volatility', 'Risk-averse investors'],
  },
  {
    id: 'balanced',
    name: 'Balanced',
    icon: Target,
    color: 'purple',
    description: 'Moderate risk/reward balance',
    characteristics: ['Risk: Medium', 'Returns: 10-20%', 'Volatility: 15-30%'],
    bestFor: ['Neutral markets', 'Normal conditions', 'Balanced portfolios'],
  },
  {
    id: 'aggressive',
    name: 'Aggressive',
    icon: Zap,
    color: 'orange',
    description: 'High risk, high reward',
    characteristics: ['Risk: High', 'Returns: 20-50%', 'Volatility: >30%'],
    bestFor: ['Bull markets', 'Strong trends', 'Risk-tolerant traders'],
  },
  {
    id: 'adaptive',
    name: 'AI Adaptive',
    icon: Brain,
    color: 'green',
    description: 'AI-driven dynamic strategy',
    characteristics: ['Risk: Dynamic', 'Returns: AI-optimized', 'Adapts to conditions'],
    bestFor: ['All market conditions', 'Automated trading', 'Maximum flexibility'],
  },
];

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export function StrategySelector({
  credentialId,
  currentStrategy,
  marketConditions,
  onStrategyChange,
}: StrategySelectorProps) {
  const [isChanging, setIsChanging] = useState(false);
  const [showTimeline, setShowTimeline] = useState(false);

  const currentStrategyId = currentStrategy?.current_strategy || 'balanced';

  const getAIRecommendation = () => {
    if (!marketConditions) return null;

    const { volatility, sentiment, liquidity } = marketConditions;

    if (volatility > 30 || liquidity < 1000000) {
      return {
        strategy: 'conservative',
        reason: 'High volatility and/or low liquidity detected. Conservative approach recommended.',
        confidence: 85,
      };
    }

    if (sentiment === 'bullish' && volatility < 20 && liquidity > 5000000) {
      return {
        strategy: 'aggressive',
        reason: 'Strong bullish sentiment with low volatility and high liquidity. Favorable for aggressive trading.',
        confidence: 92,
      };
    }

    if (volatility > 15 && volatility < 30) {
      return {
        strategy: 'balanced',
        reason: 'Moderate market conditions. Balanced strategy provides good risk/reward ratio.',
        confidence: 78,
      };
    }

    return {
      strategy: 'adaptive',
      reason: 'Market conditions are changing. AI Adaptive strategy will adjust dynamically.',
      confidence: 88,
    };
  };

  const aiRecommendation = getAIRecommendation();

  const handleStrategyChange = async (strategyId: string) => {
    if (!credentialId || strategyId === currentStrategyId) return;

    setIsChanging(true);
    try {
      const response = await fetch(`${API_BASE}/api/demo/strategy/change`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          credential_id: credentialId,
          strategy: strategyId,
        }),
      });

      if (!response.ok) throw new Error('Failed to change strategy');

      const result = await response.json();
      onStrategyChange?.(strategyId);
    } catch (error) {
      console.error('Strategy change error:', error);
    } finally {
      setIsChanging(false);
    }
  };

  return (
    <div className="space-y-6">
      <Card className="overflow-hidden">
        <CardHeader className="bg-gradient-to-r from-indigo-500 to-purple-600 text-white">
          <CardTitle className="flex items-center gap-2">
            <Brain className="h-6 w-6" />
            Strategy Selection & Management
          </CardTitle>
          <CardDescription className="text-indigo-100">
            Choose or let AI select the optimal trading strategy based on market conditions
          </CardDescription>
        </CardHeader>

        <CardContent className="p-6 space-y-6">
          {/* Current Strategy Display */}
          <div className="bg-gradient-to-br from-blue-50 to-indigo-50 p-4 rounded-lg border-2 border-indigo-200">
            <div className="flex items-center justify-between mb-3">
              <div>
                <p className="text-sm text-indigo-700 font-medium">Current Strategy</p>
                <p className="text-2xl font-bold text-indigo-900 capitalize">
                  {currentStrategyId}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse" />
                <span className="text-xs font-semibold text-green-700 bg-green-100 px-2 py-1 rounded-full">
                  Active
                </span>
              </div>
            </div>
            {currentStrategy?.reason && (
              <div className="flex items-start gap-2 text-sm text-indigo-800">
                <Sparkles className="h-4 w-4 mt-0.5 flex-shrink-0" />
                <p>{currentStrategy.reason}</p>
              </div>
            )}
          </div>

          {/* AI Recommendation */}
          {aiRecommendation && marketConditions && (
            <div className={cn(
              "p-4 rounded-lg border-2 transition-all duration-300",
              aiRecommendation.strategy === currentStrategyId
                ? "bg-green-50 border-green-300"
                : "bg-amber-50 border-amber-300"
            )}>
              <div className="flex items-start gap-3">
                <div className={cn(
                  "p-2 rounded-lg",
                  aiRecommendation.strategy === currentStrategyId
                    ? "bg-green-100"
                    : "bg-amber-100"
                )}>
                  {aiRecommendation.strategy === currentStrategyId ? (
                    <Check className="h-5 w-5 text-green-600" />
                  ) : (
                    <AlertCircle className="h-5 w-5 text-amber-600" />
                  )}
                </div>
                <div className="flex-1">
                  <div className="flex items-center justify-between mb-2">
                    <p className="font-semibold text-gray-900">AI Recommendation</p>
                    <div className="flex items-center gap-2">
                      <div className="w-16 bg-gray-200 rounded-full h-2">
                        <div
                          className="bg-gradient-to-r from-blue-500 to-green-500 h-2 rounded-full transition-all duration-500"
                          style={{ width: `${aiRecommendation.confidence}%` }}
                        />
                      </div>
                      <span className="text-xs font-semibold text-gray-700">
                        {aiRecommendation.confidence}%
                      </span>
                    </div>
                  </div>
                  <p className="text-sm text-gray-700 mb-2">{aiRecommendation.reason}</p>
                  {aiRecommendation.strategy !== currentStrategyId && (
                    <Button
                      size="sm"
                      onClick={() => handleStrategyChange(aiRecommendation.strategy)}
                      disabled={!credentialId || isChanging}
                      className="bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700"
                    >
                      <Brain className="h-3 w-3 mr-1" />
                      Switch to {aiRecommendation.strategy}
                    </Button>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* Market Condition Indicators */}
          {marketConditions && (
            <div className="grid grid-cols-3 gap-3">
              <div className="bg-gradient-to-br from-purple-50 to-purple-100 p-3 rounded-lg border border-purple-200">
                <div className="flex items-center gap-2 mb-1">
                  <Activity className="h-4 w-4 text-purple-600" />
                  <span className="text-xs text-purple-700 font-medium">Volatility</span>
                </div>
                <p className="text-xl font-bold text-purple-900">
                  {marketConditions.volatility.toFixed(1)}%
                </p>
              </div>
              <div className={cn(
                "p-3 rounded-lg border",
                marketConditions.sentiment === 'bullish' && "bg-gradient-to-br from-green-50 to-green-100 border-green-200",
                marketConditions.sentiment === 'bearish' && "bg-gradient-to-br from-red-50 to-red-100 border-red-200",
                marketConditions.sentiment === 'neutral' && "bg-gradient-to-br from-gray-50 to-gray-100 border-gray-200"
              )}>
                <div className="flex items-center gap-2 mb-1">
                  <TrendingUp className={cn(
                    "h-4 w-4",
                    marketConditions.sentiment === 'bullish' && "text-green-600",
                    marketConditions.sentiment === 'bearish' && "text-red-600",
                    marketConditions.sentiment === 'neutral' && "text-gray-600"
                  )} />
                  <span className={cn(
                    "text-xs font-medium",
                    marketConditions.sentiment === 'bullish' && "text-green-700",
                    marketConditions.sentiment === 'bearish' && "text-red-700",
                    marketConditions.sentiment === 'neutral' && "text-gray-700"
                  )}>Sentiment</span>
                </div>
                <p className={cn(
                  "text-xl font-bold capitalize",
                  marketConditions.sentiment === 'bullish' && "text-green-900",
                  marketConditions.sentiment === 'bearish' && "text-red-900",
                  marketConditions.sentiment === 'neutral' && "text-gray-900"
                )}>
                  {marketConditions.sentiment}
                </p>
              </div>
              <div className="bg-gradient-to-br from-blue-50 to-blue-100 p-3 rounded-lg border border-blue-200">
                <div className="flex items-center gap-2 mb-1">
                  <Activity className="h-4 w-4 text-blue-600" />
                  <span className="text-xs text-blue-700 font-medium">Liquidity</span>
                </div>
                <p className="text-xl font-bold text-blue-900">
                  ${(marketConditions.liquidity / 1000000).toFixed(1)}M
                </p>
              </div>
            </div>
          )}

          {/* Strategy Options */}
          <div>
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-semibold text-gray-900">Available Strategies</h3>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setShowTimeline(!showTimeline)}
              >
                <Clock className="h-4 w-4 mr-1" />
                {showTimeline ? 'Hide' : 'Show'} History
              </Button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {strategies.map((strategy) => {
                const Icon = strategy.icon;
                const isActive = strategy.id === currentStrategyId;
                const isRecommended = aiRecommendation?.strategy === strategy.id;

                return (
                  <button
                    key={strategy.id}
                    onClick={() => handleStrategyChange(strategy.id)}
                    disabled={isActive || !credentialId || isChanging}
                    className={cn(
                      "relative text-left p-4 rounded-lg border-2 transition-all duration-300",
                      "hover:shadow-md disabled:cursor-not-allowed",
                      isActive && "ring-2 ring-offset-2",
                      strategy.color === 'blue' && (isActive ? "bg-blue-50 border-blue-400 ring-blue-400" : "border-blue-200 hover:border-blue-300"),
                      strategy.color === 'purple' && (isActive ? "bg-purple-50 border-purple-400 ring-purple-400" : "border-purple-200 hover:border-purple-300"),
                      strategy.color === 'orange' && (isActive ? "bg-orange-50 border-orange-400 ring-orange-400" : "border-orange-200 hover:border-orange-300"),
                      strategy.color === 'green' && (isActive ? "bg-green-50 border-green-400 ring-green-400" : "border-green-200 hover:border-green-300"),
                      !isActive && "bg-white hover:scale-[1.02]"
                    )}
                  >
                    {isRecommended && !isActive && (
                      <div className="absolute -top-2 -right-2 bg-gradient-to-r from-yellow-400 to-orange-500 text-white text-xs font-bold px-2 py-1 rounded-full shadow-lg animate-pulse">
                        AI Pick
                      </div>
                    )}
                    {isActive && (
                      <div className="absolute -top-2 -right-2 bg-green-500 text-white p-1 rounded-full shadow-lg">
                        <Check className="h-4 w-4" />
                      </div>
                    )}
                    <div className="flex items-start gap-3">
                      <div className={cn(
                        "p-2 rounded-lg",
                        strategy.color === 'blue' && "bg-blue-100",
                        strategy.color === 'purple' && "bg-purple-100",
                        strategy.color === 'orange' && "bg-orange-100",
                        strategy.color === 'green' && "bg-green-100"
                      )}>
                        <Icon className={cn(
                          "h-5 w-5",
                          strategy.color === 'blue' && "text-blue-600",
                          strategy.color === 'purple' && "text-purple-600",
                          strategy.color === 'orange' && "text-orange-600",
                          strategy.color === 'green' && "text-green-600"
                        )} />
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="font-semibold text-gray-900 mb-1">{strategy.name}</p>
                        <p className="text-xs text-gray-600 mb-2">{strategy.description}</p>
                        <div className="space-y-1">
                          {strategy.characteristics.map((char, i) => (
                            <div key={i} className="flex items-center gap-1 text-xs text-gray-600">
                              <div className="w-1 h-1 bg-gray-400 rounded-full" />
                              {char}
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Strategy Timeline */}
          {showTimeline && currentStrategy && (
            <div className="border-t pt-4">
              <h4 className="text-sm font-semibold text-gray-900 mb-3">Strategy History</h4>
              <div className="space-y-2">
                <div className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg">
                  <div className="w-2 h-2 bg-green-500 rounded-full mt-2" />
                  <div className="flex-1">
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-medium text-gray-900 capitalize">
                        {currentStrategy.current_strategy}
                      </span>
                      <span className="text-xs text-gray-500">
                        {new Date(currentStrategy.timestamp).toLocaleTimeString()}
                      </span>
                    </div>
                    <p className="text-sm text-gray-600">{currentStrategy.reason}</p>
                    <div className="mt-2 flex items-center gap-2">
                      <div className="flex-1 bg-gray-200 rounded-full h-1.5">
                        <div
                          className="bg-gradient-to-r from-green-500 to-blue-500 h-1.5 rounded-full"
                          style={{ width: `${currentStrategy.ai_confidence * 100}%` }}
                        />
                      </div>
                      <span className="text-xs text-gray-600">
                        {(currentStrategy.ai_confidence * 100).toFixed(0)}%
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
