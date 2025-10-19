'use client';

import { useState, useEffect } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Bot, Play, Pause, StopCircle, TrendingUp, TrendingDown, Activity, Clock } from 'lucide-react';

interface AgentStatus {
  credential_id: string;
  agent_purpose: string;
  status: 'running' | 'paused' | 'stopped';
  strategy: string;
  trades_executed: number;
  total_pnl: number;
  pnl_percent: number;
  uptime_hours: number;
  last_trade_time?: string;
  current_position?: {
    token: string;
    amount: number;
    value_usd: number;
  };
}

interface AgentDashboardProps {
  credentialId?: string;
  onStart?: () => void;
  onStop?: () => void;
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export function AgentDashboard({ credentialId, onStart, onStop }: AgentDashboardProps) {
  const [agents, setAgents] = useState<AgentStatus[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch agent status from API
  useEffect(() => {
    const fetchAgent = async () => {
      if (!credentialId) {
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        const response = await fetch(
          `${API_BASE}/api/demo/agents/status/${credentialId}`
        );

        if (response.status === 404) {
          // Agent doesn't exist yet
          setAgents([]);
          setError(null);
        } else if (!response.ok) {
          throw new Error('Failed to fetch agent status');
        } else {
          const agentData = await response.json();
          setAgents([agentData]);
          setError(null);
        }
      } catch (err) {
        console.error('Failed to fetch agent:', err);
        setError(err instanceof Error ? err.message : 'Failed to load agent');
      } finally {
        setLoading(false);
      }
    };

    fetchAgent();

    // Poll for updates every 5 seconds if agent is running
    const interval = setInterval(() => {
      if (credentialId && agents.length > 0 && agents[0].status === 'running') {
        fetchAgent();
      }
    }, 5000);

    return () => clearInterval(interval);
  }, [credentialId]);

  const handleStart = async (agentId: string) => {
    try {
      const response = await fetch(`${API_BASE}/api/demo/agents/start`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ credential_id: agentId })
      });

      if (!response.ok) {
        throw new Error('Failed to start agent');
      }

      const { agent } = await response.json();
      setAgents(prev => prev.map(a =>
        a.credential_id === agentId ? agent : a
      ));
      onStart?.();
    } catch (err) {
      console.error('Failed to start agent:', err);
      alert('Failed to start agent. Make sure the backend is running.');
    }
  };

  const handlePause = async (agentId: string) => {
    try {
      const response = await fetch(`${API_BASE}/api/demo/agents/pause`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ credential_id: agentId })
      });

      if (!response.ok) {
        throw new Error('Failed to pause agent');
      }

      const { agent } = await response.json();
      setAgents(prev => prev.map(a =>
        a.credential_id === agentId ? agent : a
      ));
    } catch (err) {
      console.error('Failed to pause agent:', err);
      alert('Failed to pause agent');
    }
  };

  const handleStop = async (agentId: string) => {
    try {
      const response = await fetch(`${API_BASE}/api/demo/agents/stop`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ credential_id: agentId })
      });

      if (!response.ok) {
        throw new Error('Failed to stop agent');
      }

      const { agent } = await response.json();
      setAgents(prev => prev.map(a =>
        a.credential_id === agentId ? agent : a
      ));
      onStop?.();
    } catch (err) {
      console.error('Failed to stop agent:', err);
      alert('Failed to stop agent');
    }
  };

  if (loading) {
    return (
      <Card className="p-6">
        <div className="flex items-center justify-center py-8">
          <Activity className="h-6 w-6 animate-spin text-gray-400" />
          <span className="ml-2 text-gray-500">Loading agents...</span>
        </div>
      </Card>
    );
  }

  if (error) {
    return (
      <Card className="p-6">
        <div className="text-center py-8">
          <p className="text-red-600 mb-4">{error}</p>
          <p className="text-sm text-gray-500">Make sure the backend is running on {API_BASE}</p>
        </div>
      </Card>
    );
  }

  if (agents.length === 0) {
    return (
      <Card className="p-6">
        <div className="text-center py-8">
          <Bot className="h-12 w-12 text-gray-400 mx-auto mb-3" />
          <p className="text-gray-600">No active agents</p>
          <p className="text-sm text-gray-500 mt-1">
            {credentialId
              ? 'Create an agent using the strategy selector below'
              : 'Connect a wallet and create an agent to get started'}
          </p>
        </div>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      {/* Live Data Indicator */}
      <div className="bg-gradient-to-r from-green-50 to-blue-50 border border-green-200 rounded-lg p-3">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
          <span className="text-sm font-semibold text-gray-900">Live Agent Data from Backend API</span>
          <span className="text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded-full font-medium ml-auto">
            Real-Time Updates
          </span>
        </div>
      </div>

      {agents.map((agent) => (
        <Card key={agent.credential_id} className="p-6">
          {/* Agent Header */}
          <div className="flex items-start justify-between mb-6">
            <div className="flex items-start gap-3">
              <div className={`p-3 rounded-lg ${
                agent.status === 'running' ? 'bg-green-100' :
                agent.status === 'paused' ? 'bg-yellow-100' :
                'bg-gray-100'
              }`}>
                <Bot className={`h-6 w-6 ${
                  agent.status === 'running' ? 'text-green-600' :
                  agent.status === 'paused' ? 'text-yellow-600' :
                  'text-gray-600'
                }`} />
              </div>

              <div>
                <h3 className="font-semibold text-gray-900">{agent.agent_purpose}</h3>
                <p className="text-sm text-gray-600 capitalize">Strategy: {agent.strategy}</p>
                <span className={`inline-flex items-center px-2 py-1 rounded text-xs font-medium mt-2 ${
                  agent.status === 'running' ? 'bg-green-100 text-green-700' :
                  agent.status === 'paused' ? 'bg-yellow-100 text-yellow-700' :
                  'bg-gray-100 text-gray-700'
                }`}>
                  {agent.status === 'running' && <Activity className="h-3 w-3 mr-1 animate-pulse" />}
                  {agent.status}
                </span>
              </div>
            </div>

            {/* Control Buttons */}
            <div className="flex gap-2">
              {agent.status === 'stopped' && (
                <Button
                  size="sm"
                  onClick={() => handleStart(agent.credential_id)}
                  className="bg-green-600 hover:bg-green-700"
                >
                  <Play className="h-4 w-4 mr-1" />
                  Start
                </Button>
              )}

              {agent.status === 'running' && (
                <>
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => handlePause(agent.credential_id)}
                  >
                    <Pause className="h-4 w-4 mr-1" />
                    Pause
                  </Button>
                  <Button
                    size="sm"
                    variant="destructive"
                    onClick={() => handleStop(agent.credential_id)}
                  >
                    <StopCircle className="h-4 w-4 mr-1" />
                    Stop
                  </Button>
                </>
              )}

              {agent.status === 'paused' && (
                <>
                  <Button
                    size="sm"
                    onClick={() => handleStart(agent.credential_id)}
                    className="bg-green-600 hover:bg-green-700"
                  >
                    <Play className="h-4 w-4 mr-1" />
                    Resume
                  </Button>
                  <Button
                    size="sm"
                    variant="destructive"
                    onClick={() => handleStop(agent.credential_id)}
                  >
                    <StopCircle className="h-4 w-4 mr-1" />
                    Stop
                  </Button>
                </>
              )}
            </div>
          </div>

          {/* Performance Metrics */}
          <div className="grid grid-cols-4 gap-4 mb-6">
            <div className="p-4 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-600">Trades</p>
              <p className="text-2xl font-bold text-gray-900">{agent.trades_executed}</p>
            </div>

            <div className="p-4 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-600">Total P&L</p>
              <div className="flex items-center gap-2">
                <p className={`text-2xl font-bold ${agent.total_pnl >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                  ${agent.total_pnl.toFixed(2)}
                </p>
                {agent.total_pnl >= 0 ? (
                  <TrendingUp className="h-5 w-5 text-green-600" />
                ) : (
                  <TrendingDown className="h-5 w-5 text-red-600" />
                )}
              </div>
            </div>

            <div className="p-4 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-600">P&L %</p>
              <p className={`text-2xl font-bold ${agent.pnl_percent >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {agent.pnl_percent >= 0 ? '+' : ''}{agent.pnl_percent.toFixed(2)}%
              </p>
            </div>

            <div className="p-4 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-600 flex items-center gap-1">
                <Clock className="h-3 w-3" />
                Uptime
              </p>
              <p className="text-2xl font-bold text-gray-900">{agent.uptime_hours}h</p>
            </div>
          </div>

          {/* Current Position */}
          {agent.current_position && (
            <div className="p-4 bg-indigo-50 rounded-lg border border-indigo-200">
              <p className="text-sm font-medium text-indigo-900 mb-2">Current Position</p>
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-lg font-bold text-indigo-900">
                    {agent.current_position.amount.toFixed(4)} {agent.current_position.token}
                  </p>
                  <p className="text-sm text-indigo-700">
                    ≈ ${agent.current_position.value_usd.toLocaleString()}
                  </p>
                </div>
                {agent.last_trade_time && (
                  <div className="text-right">
                    <p className="text-xs text-indigo-600">Last Trade</p>
                    <p className="text-sm text-indigo-900">
                      {new Date(agent.last_trade_time).toLocaleTimeString()}
                    </p>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Status Message */}
          {agent.status === 'running' && (
            <div className="mt-4 flex items-center gap-2 text-sm text-green-600">
              <Activity className="h-4 w-4 animate-pulse" />
              <span>Agent is actively monitoring and trading...</span>
            </div>
          )}
        </Card>
      ))}
    </div>
  );
}
