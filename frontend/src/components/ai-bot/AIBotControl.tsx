"use client";

import { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Brain, Play, Square, Activity, TrendingUp, Shield } from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

interface AIBotControlProps {
  walletAddress: string;
  permissions: any;
  onStart: (config: BotConfig) => void;
  onStop: () => void;
  isRunning: boolean;
}

interface BotConfig {
  risk_level: 'low' | 'medium' | 'high';
  max_trade_size?: number;
}

export function AIBotControl({
  walletAddress,
  permissions,
  onStart,
  onStop,
  isRunning
}: AIBotControlProps) {
  const [riskLevel, setRiskLevel] = useState<'low' | 'medium' | 'high'>('medium');
  const [maxTradeSize, setMaxTradeSize] = useState<number | undefined>();
  const { toast } = useToast();

  const handleStart = () => {
    if (!walletAddress) {
      toast({
        title: "Wallet not connected",
        description: "Please connect your wallet first",
        variant: "destructive"
      });
      return;
    }

    const config: BotConfig = {
      risk_level: riskLevel,
      max_trade_size: maxTradeSize
    };

    onStart(config);
  };

  const getRiskInfo = (level: string) => {
    switch (level) {
      case 'low':
        return {
          icon: <Shield className="h-5 w-5 text-green-500" />,
          color: 'text-green-500',
          bgColor: 'bg-green-500/10',
          title: 'Conservative',
          description: 'DCA & Safe Yields',
          strategies: ['DCA', 'Established Yield Farms'],
          tradeSize: '50% of max',
          apyRange: '10-30%',
          frequency: 'Daily',
          expectedReturn: '8-12% annual'
        };
      case 'medium':
        return {
          icon: <Activity className="h-5 w-5 text-yellow-500" />,
          color: 'text-yellow-500',
          bgColor: 'bg-yellow-500/10',
          title: 'Balanced',
          description: 'All Strategies',
          strategies: ['DCA', 'Grid Trading', 'Yield Optimizer', 'Arbitrage'],
          tradeSize: '100% of max',
          apyRange: '15-50%',
          frequency: 'Hourly',
          expectedReturn: '15-25% annual'
        };
      case 'high':
        return {
          icon: <TrendingUp className="h-5 w-5 text-red-500" />,
          color: 'text-red-500',
          bgColor: 'bg-red-500/10',
          title: 'Aggressive',
          description: 'Arbitrage & High Yields',
          strategies: ['Arbitrage', 'High-APY Farms', 'Volatile Grid'],
          tradeSize: '150% of max',
          apyRange: '30%+',
          frequency: 'Minutes',
          expectedReturn: '30-50%+ annual'
        };
      default:
        return null;
    }
  };

  const currentRiskInfo = getRiskInfo(riskLevel);

  return (
    <Card className="border-2">
      <CardHeader>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Brain className="h-6 w-6 text-primary" />
            <div>
              <CardTitle>AI Trading Bot</CardTitle>
              <CardDescription>
                You set risk, AI does everything else
              </CardDescription>
            </div>
          </div>
          {isRunning && (
            <div className="flex items-center gap-2 px-3 py-1 bg-green-500/10 rounded-full">
              <div className="h-2 w-2 rounded-full bg-green-500 animate-pulse" />
              <span className="text-sm text-green-500 font-medium">Active</span>
            </div>
          )}
        </div>
      </CardHeader>

      <CardContent className="space-y-6">
        {!isRunning ? (
          <>
            {/* Risk Level Selection */}
            <div className="space-y-2">
              <Label htmlFor="risk-level" className="text-base font-semibold">
                Risk Level
              </Label>
              <Select value={riskLevel} onValueChange={(v) => setRiskLevel(v as any)}>
                <SelectTrigger id="risk-level" className="w-full h-12">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="low">
                    <div className="flex items-center gap-2">
                      <Shield className="h-4 w-4 text-green-500" />
                      <span>Low Risk - Conservative</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="medium">
                    <div className="flex items-center gap-2">
                      <Activity className="h-4 w-4 text-yellow-500" />
                      <span>Medium Risk - Balanced</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="high">
                    <div className="flex items-center gap-2">
                      <TrendingUp className="h-4 w-4 text-red-500" />
                      <span>High Risk - Aggressive</span>
                    </div>
                  </SelectItem>
                </SelectContent>
              </Select>
            </div>

            {/* Risk Info Card */}
            {currentRiskInfo && (
              <Card className={currentRiskInfo.bgColor}>
                <CardContent className="pt-6">
                  <div className="space-y-4">
                    <div className="flex items-center gap-2">
                      {currentRiskInfo.icon}
                      <div>
                        <h3 className={`font-bold text-lg ${currentRiskInfo.color}`}>
                          {currentRiskInfo.title}
                        </h3>
                        <p className="text-sm text-muted-foreground">
                          {currentRiskInfo.description}
                        </p>
                      </div>
                    </div>

                    <div className="grid grid-cols-2 gap-4 text-sm">
                      <div>
                        <p className="text-muted-foreground">Strategies</p>
                        <div className="flex flex-wrap gap-1 mt-1">
                          {currentRiskInfo.strategies.map((s, i) => (
                            <span key={i} className="px-2 py-0.5 bg-background rounded text-xs">
                              {s}
                            </span>
                          ))}
                        </div>
                      </div>
                      <div>
                        <p className="text-muted-foreground">Trade Size</p>
                        <p className="font-medium">{currentRiskInfo.tradeSize}</p>
                      </div>
                      <div>
                        <p className="text-muted-foreground">APY Range</p>
                        <p className="font-medium">{currentRiskInfo.apyRange}</p>
                      </div>
                      <div>
                        <p className="text-muted-foreground">Frequency</p>
                        <p className="font-medium">{currentRiskInfo.frequency}</p>
                      </div>
                      <div className="col-span-2">
                        <p className="text-muted-foreground">Expected Return</p>
                        <p className={`font-bold text-lg ${currentRiskInfo.color}`}>
                          {currentRiskInfo.expectedReturn}
                        </p>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Start Button */}
            <Button
              onClick={handleStart}
              className="w-full h-12 text-lg"
              size="lg"
            >
              <Play className="h-5 w-5 mr-2" />
              Start AI Trading Bot
            </Button>

            <p className="text-xs text-center text-muted-foreground">
              AI will analyze markets, select strategies, and execute trades automatically
              within your {riskLevel} risk constraints.
            </p>
          </>
        ) : (
          <>
            {/* Running State */}
            <div className="space-y-4">
              <Card className={currentRiskInfo?.bgColor}>
                <CardContent className="pt-6">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      {currentRiskInfo?.icon}
                      <div>
                        <h3 className="font-bold">Active: {currentRiskInfo?.title}</h3>
                        <p className="text-sm text-muted-foreground">
                          AI is monitoring and trading
                        </p>
                      </div>
                    </div>
                    <Brain className="h-12 w-12 text-primary animate-pulse" />
                  </div>
                </CardContent>
              </Card>

              <Button
                onClick={onStop}
                variant="destructive"
                className="w-full h-12"
                size="lg"
              >
                <Square className="h-5 w-5 mr-2" />
                Stop Bot
              </Button>

              <p className="text-xs text-center text-muted-foreground">
                Watch the AI activity feed below to see real-time decisions and trades
              </p>
            </div>
          </>
        )}
      </CardContent>
    </Card>
  );
}
