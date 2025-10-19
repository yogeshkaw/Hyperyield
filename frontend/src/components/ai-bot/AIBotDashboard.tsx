"use client";

import { AIBotControl } from './AIBotControl';
import { AIActivityFeed } from './AIActivityFeed';
import { AIStatsPanel } from './AIStatsPanel';
import { useAIBot } from '@/hooks/useAIBot';
import { useToast } from '@/hooks/use-toast';

interface AIBotDashboardProps {
  walletAddress: string;
  permissions?: any;
}

export function AIBotDashboard({ walletAddress, permissions }: AIBotDashboardProps) {
  const { toast } = useToast();

  const {
    isRunning,
    session,
    messages,
    stats,
    isConnected,
    startBot,
    stopBot
  } = useAIBot(walletAddress, permissions);

  const handleStart = async (config: any) => {
    try {
      const result = await startBot(config);

      toast({
        title: "🤖 AI Bot Started",
        description: (
          <div className="space-y-2">
            <p>Risk Level: <strong>{result.risk_level.toUpperCase()}</strong></p>
            <p>Strategy: <strong>{result.ai_decision.selected_strategy}</strong></p>
            <p className="text-sm text-muted-foreground">
              {result.ai_decision.reasoning}
            </p>
          </div>
        )
      });
    } catch (error) {
      toast({
        title: "Failed to start bot",
        description: error instanceof Error ? error.message : "Unknown error",
        variant: "destructive"
      });
    }
  };

  const handleStop = async () => {
    try {
      await stopBot();

      toast({
        title: "Bot Stopped",
        description: `Completed ${stats.totalTrades} trades with $${stats.totalProfit.toFixed(2)} profit`
      });
    } catch (error) {
      toast({
        title: "Failed to stop bot",
        description: error instanceof Error ? error.message : "Unknown error",
        variant: "destructive"
      });
    }
  };

  return (
    <div className="space-y-6">
      {/* Control Panel */}
      <AIBotControl
        walletAddress={walletAddress}
        permissions={permissions}
        onStart={handleStart}
        onStop={handleStop}
        isRunning={isRunning}
      />

      {/* Stats (when running) */}
      {isRunning && session && (
        <AIStatsPanel
          session={session}
          stats={stats}
        />
      )}

      {/* Activity Feed */}
      <AIActivityFeed
        messages={messages}
        isConnected={isConnected}
      />
    </div>
  );
}
