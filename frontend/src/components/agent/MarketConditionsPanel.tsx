'use client';

import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { MarketCondition } from '@/hooks/useAgentWebSocket';
import { TrendingUp, TrendingDown, Activity, DollarSign, Droplets, Lightbulb } from 'lucide-react';
import { cn } from '@/lib/utils';

interface MarketConditionsPanelProps {
  conditions: MarketCondition;
}

export function MarketConditionsPanel({ conditions }: MarketConditionsPanelProps) {
  const { volatility, sentiment, liquidity, volume_24h, recommendation } = conditions;

  const getVolatilityLevel = () => {
    if (volatility < 15) return { level: 'Low', color: 'green', bg: 'bg-green-100', text: 'text-green-700' };
    if (volatility < 30) return { level: 'Moderate', color: 'yellow', bg: 'bg-yellow-100', text: 'text-yellow-700' };
    return { level: 'High', color: 'red', bg: 'bg-red-100', text: 'text-red-700' };
  };

  const volatilityLevel = getVolatilityLevel();

  return (
    <Card className="overflow-hidden">
      <CardHeader className="bg-gradient-to-r from-cyan-500 to-blue-600 text-white pb-4">
        <CardTitle className="flex items-center gap-2">
          <Activity className="h-5 w-5" />
          Live Market Conditions
        </CardTitle>
      </CardHeader>
      <CardContent className="p-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          {/* Volatility */}
          <div className={cn(
            "p-4 rounded-lg border-2 transition-all duration-300",
            volatilityLevel.color === 'green' && "bg-green-50 border-green-200",
            volatilityLevel.color === 'yellow' && "bg-yellow-50 border-yellow-200",
            volatilityLevel.color === 'red' && "bg-red-50 border-red-200"
          )}>
            <div className="flex items-center gap-2 mb-2">
              <Activity className={cn(
                "h-4 w-4",
                volatilityLevel.color === 'green' && "text-green-600",
                volatilityLevel.color === 'yellow' && "text-yellow-600",
                volatilityLevel.color === 'red' && "text-red-600"
              )} />
              <span className="text-xs font-medium text-gray-600">Volatility</span>
            </div>
            <p className="text-2xl font-bold text-gray-900 mb-1">
              {volatility.toFixed(1)}%
            </p>
            <span className={cn(
              "text-xs font-semibold px-2 py-1 rounded-full",
              volatilityLevel.bg,
              volatilityLevel.text
            )}>
              {volatilityLevel.level}
            </span>
          </div>

          {/* Sentiment */}
          <div className={cn(
            "p-4 rounded-lg border-2 transition-all duration-300",
            sentiment === 'bullish' && "bg-green-50 border-green-200",
            sentiment === 'bearish' && "bg-red-50 border-red-200",
            sentiment === 'neutral' && "bg-gray-50 border-gray-200"
          )}>
            <div className="flex items-center gap-2 mb-2">
              {sentiment === 'bullish' ? (
                <TrendingUp className="h-4 w-4 text-green-600" />
              ) : sentiment === 'bearish' ? (
                <TrendingDown className="h-4 w-4 text-red-600" />
              ) : (
                <Activity className="h-4 w-4 text-gray-600" />
              )}
              <span className="text-xs font-medium text-gray-600">Sentiment</span>
            </div>
            <p className={cn(
              "text-2xl font-bold capitalize mb-1",
              sentiment === 'bullish' && "text-green-900",
              sentiment === 'bearish' && "text-red-900",
              sentiment === 'neutral' && "text-gray-900"
            )}>
              {sentiment}
            </p>
            <div className="flex gap-1 mt-2">
              {[...Array(3)].map((_, i) => (
                <div
                  key={i}
                  className={cn(
                    "flex-1 h-1.5 rounded-full transition-all duration-500",
                    sentiment === 'bullish' && i <= 2 && "bg-green-500",
                    sentiment === 'bearish' && i === 0 && "bg-red-500",
                    sentiment === 'neutral' && i === 1 && "bg-gray-500",
                    "bg-gray-200"
                  )}
                />
              ))}
            </div>
          </div>

          {/* Liquidity */}
          <div className="p-4 rounded-lg border-2 bg-blue-50 border-blue-200">
            <div className="flex items-center gap-2 mb-2">
              <Droplets className="h-4 w-4 text-blue-600" />
              <span className="text-xs font-medium text-gray-600">Liquidity</span>
            </div>
            <p className="text-2xl font-bold text-blue-900 mb-1">
              ${(liquidity / 1000000).toFixed(2)}M
            </p>
            <div className="relative w-full bg-blue-200 rounded-full h-2 mt-2">
              <div
                className="absolute top-0 left-0 h-2 bg-gradient-to-r from-blue-500 to-cyan-500 rounded-full transition-all duration-1000"
                style={{ width: `${Math.min((liquidity / 10000000) * 100, 100)}%` }}
              />
            </div>
          </div>

          {/* 24h Volume */}
          <div className="p-4 rounded-lg border-2 bg-purple-50 border-purple-200">
            <div className="flex items-center gap-2 mb-2">
              <DollarSign className="h-4 w-4 text-purple-600" />
              <span className="text-xs font-medium text-gray-600">24h Volume</span>
            </div>
            <p className="text-2xl font-bold text-purple-900 mb-1">
              ${(volume_24h / 1000000).toFixed(2)}M
            </p>
            <div className="flex items-center gap-1 text-xs text-purple-700 mt-2">
              <TrendingUp className="h-3 w-3" />
              <span>Active Trading</span>
            </div>
          </div>
        </div>

        {/* AI Recommendation */}
        <div className="bg-gradient-to-r from-indigo-50 to-purple-50 p-4 rounded-lg border-2 border-indigo-200">
          <div className="flex items-start gap-3">
            <div className="p-2 bg-indigo-100 rounded-lg">
              <Lightbulb className="h-5 w-5 text-indigo-600" />
            </div>
            <div className="flex-1">
              <p className="text-sm font-semibold text-indigo-900 mb-1">
                AI Market Analysis
              </p>
              <p className="text-sm text-indigo-800 leading-relaxed">
                {recommendation}
              </p>
            </div>
          </div>
        </div>

        {/* Live indicator */}
        <div className="flex items-center justify-center gap-2 mt-4 text-xs text-gray-500">
          <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
          <span>Real-time data • Updated just now</span>
        </div>
      </CardContent>
    </Card>
  );
}
