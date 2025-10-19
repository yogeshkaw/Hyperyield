"use client";

import { useEffect, useRef, useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { ScrollArea } from '@/components/ui/scroll-area';
import {
  Brain,
  Target,
  TrendingUp,
  Search,
  FileText,
  CheckCircle,
  Zap,
  DollarSign,
  RefreshCw,
  AlertCircle
} from 'lucide-react';
import { cn } from '@/lib/utils';

interface ActivityMessage {
  type: string;
  timestamp: string;
  data: any;
}

interface AIActivityFeedProps {
  messages: ActivityMessage[];
  isConnected: boolean;
}

export function AIActivityFeed({ messages, isConnected }: AIActivityFeedProps) {
  const scrollRef = useRef<HTMLDivElement>(null);
  const [autoScroll, setAutoScroll] = useState(true);

  useEffect(() => {
    if (autoScroll && scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, autoScroll]);

  const getMessageIcon = (type: string) => {
    switch (type) {
      case 'ai_thinking':
        return <Brain className="h-4 w-4 text-blue-500" />;
      case 'strategy_selected':
        return <Target className="h-4 w-4 text-purple-500" />;
      case 'market_analysis':
        return <TrendingUp className="h-4 w-4 text-cyan-500" />;
      case 'opportunity_detected':
        return <Search className="h-4 w-4 text-yellow-500" />;
      case 'trade_proposed':
        return <FileText className="h-4 w-4 text-orange-500" />;
      case 'trade_approved':
        return <CheckCircle className="h-4 w-4 text-green-500" />;
      case 'trade_executing':
        return <Zap className="h-4 w-4 text-yellow-500 animate-pulse" />;
      case 'trade_completed':
        return <DollarSign className="h-4 w-4 text-green-500" />;
      case 'strategy_switched':
        return <RefreshCw className="h-4 w-4 text-purple-500" />;
      case 'error':
        return <AlertCircle className="h-4 w-4 text-red-500" />;
      default:
        return <Brain className="h-4 w-4 text-gray-500" />;
    }
  };

  const formatMessage = (msg: ActivityMessage) => {
    const { type, data } = msg;

    switch (type) {
      case 'ai_thinking':
        return data.thought;

      case 'strategy_selected':
        return (
          <div>
            <div className="font-medium">
              Selected: {data.strategy.toUpperCase()} ({(data.confidence * 100).toFixed(0)}% confident)
            </div>
            <div className="text-sm text-muted-foreground">{data.reasoning}</div>
          </div>
        );

      case 'market_analysis':
        return (
          <div>
            <div className="font-medium">Market Update</div>
            <div className="text-sm">
              Volatility: {data.volatility?.toFixed(1)}% | State: {data.state} | Sentiment: {data.sentiment}
            </div>
          </div>
        );

      case 'opportunity_detected':
        return (
          <div>
            <div className="font-medium">
              Found: {data.type.toUpperCase()} - {data.profit_percent?.toFixed(2)}% profit
            </div>
            <div className="text-sm text-muted-foreground">
              {data.pair || data.token} | Est. profit: ${data.estimated_profit?.toFixed(2)}
            </div>
          </div>
        );

      case 'trade_proposed':
        return (
          <div className="font-medium">
            Proposed {data.count} trade{data.count !== 1 ? 's' : ''}
          </div>
        );

      case 'trade_approved':
        return (
          <div className="font-medium">
            ✅ Approved: {data.approved_count} | ❌ Rejected: {data.rejected_count}
          </div>
        );

      case 'trade_executing':
        return (
          <div>
            <div className="font-medium">
              Executing: {data.trade?.action} {data.trade?.from_token} → {data.trade?.to_token}
            </div>
            <div className="text-sm text-muted-foreground">
              Amount: ${data.trade?.amount?.toFixed(2)}
            </div>
          </div>
        );

      case 'trade_completed':
        return (
          <div>
            <div className={cn(
              "font-bold",
              data.success ? "text-green-500" : "text-red-500"
            )}>
              {data.success ? '✅' : '❌'} {data.success ? 'Profit' : 'Loss'}: ${Math.abs(data.profit || 0).toFixed(2)}
            </div>
            {data.tx_hash && (
              <div className="text-xs text-muted-foreground truncate">
                Tx: {data.tx_hash.substring(0, 20)}...
              </div>
            )}
          </div>
        );

      case 'strategy_switched':
        return (
          <div>
            <div className="font-medium">
              Strategy Switch: {data.old_strategy} → {data.new_strategy}
            </div>
            <div className="text-sm text-muted-foreground">{data.reason}</div>
          </div>
        );

      case 'error':
        return (
          <div className="text-red-500">
            <div className="font-medium">Error: {data.error}</div>
          </div>
        );

      default:
        return JSON.stringify(data);
    }
  };

  const formatTime = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    });
  };

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="flex items-center gap-2">
              <Brain className="h-5 w-5" />
              AI Activity Feed
            </CardTitle>
            <CardDescription>
              Watch the AI think, decide, and trade in real-time
            </CardDescription>
          </div>
          <div className={cn(
            "flex items-center gap-2 px-3 py-1 rounded-full text-sm",
            isConnected
              ? "bg-green-500/10 text-green-500"
              : "bg-red-500/10 text-red-500"
          )}>
            <div className={cn(
              "h-2 w-2 rounded-full",
              isConnected ? "bg-green-500 animate-pulse" : "bg-red-500"
            )} />
            {isConnected ? 'Live' : 'Disconnected'}
          </div>
        </div>
      </CardHeader>

      <CardContent>
        <ScrollArea
          ref={scrollRef}
          className="h-[500px] w-full rounded-md border p-4"
          onScroll={(e) => {
            const target = e.target as HTMLDivElement;
            const isAtBottom = target.scrollHeight - target.scrollTop <= target.clientHeight + 10;
            setAutoScroll(isAtBottom);
          }}
        >
          {messages.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-muted-foreground">
              <Brain className="h-12 w-12 mb-4 opacity-20" />
              <p>Waiting for AI activity...</p>
              <p className="text-sm">Messages will appear here when bot starts</p>
            </div>
          ) : (
            <div className="space-y-4">
              {messages.map((msg, index) => (
                <div
                  key={index}
                  className="flex gap-3 p-3 rounded-lg bg-muted/50 hover:bg-muted transition-colors"
                >
                  <div className="flex-shrink-0 mt-1">
                    {getMessageIcon(msg.type)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="text-xs text-muted-foreground mb-1">
                      {formatTime(msg.timestamp)}
                    </div>
                    <div className="text-sm">
                      {formatMessage(msg)}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </ScrollArea>

        {!autoScroll && messages.length > 0 && (
          <div className="mt-2 text-center">
            <button
              onClick={() => {
                setAutoScroll(true);
                if (scrollRef.current) {
                  scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
                }
              }}
              className="text-sm text-primary hover:underline"
            >
              ↓ Scroll to latest
            </button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
