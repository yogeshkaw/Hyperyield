'use client';

import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Button } from '@/components/ui/button';
import { MessageSquare, ChevronDown, ChevronUp, Bot } from 'lucide-react';
import { AgentType } from '@/hooks/useAgentWebSocket';
import { cn } from '@/lib/utils';

interface CommunicationLogProps {
  log: Array<{
    timestamp: string;
    from: AgentType;
    to: AgentType;
    message: string;
  }>;
}

const agentColors: Record<AgentType, string> = {
  market_analyzer: 'blue',
  risk_manager: 'orange',
  strategy_selector: 'purple',
  execution_agent: 'green',
};

const agentNames: Record<AgentType, string> = {
  market_analyzer: 'Market Analyzer',
  risk_manager: 'Risk Manager',
  strategy_selector: 'Strategy Selector',
  execution_agent: 'Execution Agent',
};

export function AgentCommunicationLog({ log }: CommunicationLogProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const displayedLog = isExpanded ? log : log.slice(0, 5);

  const getAgentColor = (agent: AgentType, type: 'bg' | 'text' | 'border') => {
    const color = agentColors[agent];
    if (type === 'bg') {
      return {
        blue: 'bg-blue-100',
        orange: 'bg-orange-100',
        purple: 'bg-purple-100',
        green: 'bg-green-100',
      }[color];
    }
    if (type === 'text') {
      return {
        blue: 'text-blue-700',
        orange: 'text-orange-700',
        purple: 'text-purple-700',
        green: 'text-green-700',
      }[color];
    }
    return {
      blue: 'border-blue-300',
      orange: 'border-orange-300',
      purple: 'border-purple-300',
      green: 'border-green-300',
    }[color];
  };

  const formatTime = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
    });
  };

  return (
    <Card>
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="flex items-center gap-2 text-lg">
            <MessageSquare className="h-5 w-5 text-purple-600" />
            Agent Communication Log
          </CardTitle>
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
            <span className="text-xs text-gray-600">{log.length} messages</span>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <ScrollArea className="h-[400px] pr-4">
          <div className="space-y-3">
            {displayedLog.map((entry, index) => (
              <div
                key={index}
                className="relative animate-in slide-in-from-top-2 duration-300"
                style={{ animationDelay: `${index * 50}ms` }}
              >
                <div className="flex items-start gap-3">
                  {/* Timeline connector */}
                  {index < displayedLog.length - 1 && (
                    <div className="absolute left-[15px] top-8 w-0.5 h-full bg-gradient-to-b from-gray-300 to-transparent" />
                  )}

                  {/* From Agent Icon */}
                  <div className={cn(
                    "relative z-10 p-2 rounded-full border-2 flex-shrink-0",
                    getAgentColor(entry.from, 'bg'),
                    getAgentColor(entry.from, 'border')
                  )}>
                    <Bot className={cn(
                      "h-3 w-3",
                      getAgentColor(entry.from, 'text')
                    )} />
                  </div>

                  {/* Message Content */}
                  <div className="flex-1 min-w-0">
                    <div className="bg-gray-50 p-3 rounded-lg border border-gray-200">
                      <div className="flex items-center justify-between mb-2">
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className={cn(
                            "text-xs font-semibold",
                            getAgentColor(entry.from, 'text')
                          )}>
                            {agentNames[entry.from]}
                          </span>
                          <span className="text-gray-400">→</span>
                          <span className={cn(
                            "text-xs font-semibold",
                            getAgentColor(entry.to, 'text')
                          )}>
                            {agentNames[entry.to]}
                          </span>
                        </div>
                        <span className="text-xs text-gray-500 flex-shrink-0 ml-2">
                          {formatTime(entry.timestamp)}
                        </span>
                      </div>
                      <p className="text-sm text-gray-700 leading-relaxed">
                        {entry.message}
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Expand/Collapse Button */}
          {log.length > 5 && (
            <div className="flex justify-center mt-4">
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setIsExpanded(!isExpanded)}
                className="text-xs"
              >
                {isExpanded ? (
                  <>
                    <ChevronUp className="h-4 w-4 mr-1" />
                    Show Less
                  </>
                ) : (
                  <>
                    <ChevronDown className="h-4 w-4 mr-1" />
                    Show All ({log.length - 5} more)
                  </>
                )}
              </Button>
            </div>
          )}
        </ScrollArea>
      </CardContent>
    </Card>
  );
}
