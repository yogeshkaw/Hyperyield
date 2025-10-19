"use client";

import { Card, CardContent } from '@/components/ui/card';
import { Brain, TrendingUp, Target, RefreshCw, DollarSign } from 'lucide-react';

interface AIStatsPanelProps {
  session: any;
  stats: {
    totalTrades: number;
    successfulTrades: number;
    totalProfit: number;
    strategySwitches: number;
  };
}

export function AIStatsPanel({ session, stats }: AIStatsPanelProps) {
  const winRate = stats.totalTrades > 0
    ? ((stats.successfulTrades / stats.totalTrades) * 100).toFixed(1)
    : '0';

  return (
    <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
      {/* Current Strategy */}
      <Card className="md:col-span-2">
        <CardContent className="pt-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-muted-foreground">Current Strategy</p>
              <p className="text-2xl font-bold">
                {session.ai_decision.selected_strategy.toUpperCase()}
              </p>
              <p className="text-sm text-muted-foreground mt-1">
                {(session.ai_decision.confidence * 100).toFixed(0)}% confident
              </p>
            </div>
            <Target className="h-12 w-12 text-primary opacity-20" />
          </div>
        </CardContent>
      </Card>

      {/* Total Profit */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-muted-foreground">Total Profit</p>
              <p className={`text-2xl font-bold ${stats.totalProfit >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                ${stats.totalProfit.toFixed(2)}
              </p>
            </div>
            <DollarSign className="h-8 w-8 text-green-500 opacity-20" />
          </div>
        </CardContent>
      </Card>

      {/* Win Rate */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-muted-foreground">Win Rate</p>
              <p className="text-2xl font-bold">{winRate}%</p>
              <p className="text-xs text-muted-foreground">
                {stats.successfulTrades}/{stats.totalTrades}
              </p>
            </div>
            <TrendingUp className="h-8 w-8 text-blue-500 opacity-20" />
          </div>
        </CardContent>
      </Card>

      {/* Strategy Switches */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-muted-foreground">Switches</p>
              <p className="text-2xl font-bold">{stats.strategySwitches}</p>
            </div>
            <RefreshCw className="h-8 w-8 text-purple-500 opacity-20" />
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
