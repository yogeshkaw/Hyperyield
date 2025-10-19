'use client';

import { useState } from 'react';
import { RiskSelector } from '@/components/agent/RiskSelector';
import { AIThinkingDisplay } from '@/components/agent/AIThinkingDisplay';
import { AgentDashboard } from '@/components/agent/AgentDashboard';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Bot, Plus, Settings, TrendingUp, ArrowLeft } from 'lucide-react';
import { useRouter } from 'next/navigation';
import { useToast } from '@/hooks/use-toast';
import { demoAgentsAPI } from '@/lib/api-client';

export default function AgentsPage() {
  const router = useRouter();
  const { toast } = useToast();
  const [view, setView] = useState<'dashboard' | 'config' | 'ai-decision'>('dashboard');
  const [selectedCredential, setSelectedCredential] = useState<string | null>(null);
  const [creatingAgent, setCreatingAgent] = useState(false);
  const [aiDecision, setAiDecision] = useState<any>(null);

  const handleRiskSelected = async (riskLevel: 'low' | 'medium' | 'high') => {
    setCreatingAgent(true);

    try {
      const credentialId = `agent_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;

      // Call the risk-based agent creation endpoint
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/demo/agents/create-risk-based`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          credential_id: credentialId,
          agent_purpose: 'AI-Driven Trading Agent',
          risk_level: riskLevel,
          config: {}
        })
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to create agent');
      }

      const agent = await response.json();
      console.log('Risk-based agent created:', agent);

      // Store AI decision for display
      setAiDecision(agent.ai_decision);
      setSelectedCredential(credentialId);

      toast({
        title: 'AI Agent Created!',
        description: `AI selected ${agent.ai_decision.selected_strategy.toUpperCase()} strategy with ${(agent.ai_decision.confidence * 100).toFixed(0)}% confidence.`,
      });

      // Show AI decision view
      setView('ai-decision');

    } catch (error: any) {
      console.error('Failed to create risk-based agent:', error);
      toast({
        title: 'Failed to Create Agent',
        description: error.message,
        variant: 'destructive',
      });
      setCreatingAgent(false);
    }
  };

  const handleStartAgentFromDecision = async () => {
    if (!selectedCredential) return;

    try {
      await demoAgentsAPI.start(selectedCredential);
      toast({
        title: 'Agent Started',
        description: 'Your AI agent is now actively monitoring and trading.',
      });
      setCreatingAgent(false);
      setView('dashboard');
    } catch (error: any) {
      console.error('Failed to start agent:', error);
      toast({
        title: 'Failed to Start Agent',
        description: error.response?.data?.detail || 'Could not start agent',
        variant: 'destructive',
      });
      setCreatingAgent(false);
    }
  };

  const handleAgentStart = async () => {
    if (!selectedCredential) return;
    try {
      await demoAgentsAPI.start(selectedCredential);
      toast({
        title: 'Agent Started',
        description: 'Your AI agent is now actively monitoring and trading.',
      });
    } catch (error: any) {
      console.error('Failed to start agent:', error);
      toast({
        title: 'Failed to Start Agent',
        description: error.response?.data?.detail || 'Could not start agent',
        variant: 'destructive',
      });
    }
  };

  const handleAgentStop = async () => {
    if (!selectedCredential) return;
    try {
      await demoAgentsAPI.stop(selectedCredential);
      toast({
        title: 'Agent Stopped',
        description: 'Your AI agent has been stopped successfully.',
        variant: 'destructive',
      });
    } catch (error: any) {
      console.error('Failed to stop agent:', error);
      toast({
        title: 'Failed to Stop Agent',
        description: error.response?.data?.detail || 'Could not stop agent',
        variant: 'destructive',
      });
    }
  };

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <Bot className="h-8 w-8 text-indigo-600" />
            <h1 className="text-3xl font-bold text-gray-900">AI Trading Agents</h1>
          </div>
          <p className="text-gray-600">
            Configure and monitor your autonomous trading agents
          </p>
        </div>

        <div className="flex gap-2">
          {view === 'config' && (
            <Button variant="outline" onClick={() => setView('dashboard')}>
              <ArrowLeft className="mr-2 h-4 w-4" />
              Back
            </Button>
          )}
          <Button
            variant={view === 'dashboard' ? 'default' : 'outline'}
            onClick={() => setView('dashboard')}
          >
            <TrendingUp className="mr-2 h-4 w-4" />
            Dashboard
          </Button>
          <Button
            variant={view === 'config' ? 'default' : 'outline'}
            onClick={() => setView('config')}
          >
            <Settings className="mr-2 h-4 w-4" />
            Configure
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="p-4 hover:shadow-md transition-shadow">
          <p className="text-sm text-gray-600">DCA Strategy</p>
          <p className="text-2xl font-bold text-green-600">Low Risk</p>
          <p className="text-xs text-gray-500 mt-1">Long-term accumulation</p>
        </Card>
        <Card className="p-4 hover:shadow-md transition-shadow">
          <p className="text-sm text-gray-600">Grid Trading</p>
          <p className="text-2xl font-bold text-yellow-600">Medium Risk</p>
          <p className="text-xs text-gray-500 mt-1">Ranging markets</p>
        </Card>
        <Card className="p-4 hover:shadow-md transition-shadow">
          <p className="text-sm text-gray-600">Arbitrage</p>
          <p className="text-2xl font-bold text-orange-600">Medium-High</p>
          <p className="text-xs text-gray-500 mt-1">1-3% profit per trade</p>
        </Card>
        <Card className="p-4 hover:shadow-md transition-shadow">
          <p className="text-sm text-gray-600">Yield Optimizer</p>
          <p className="text-2xl font-bold text-purple-600">10-45% APY</p>
          <p className="text-xs text-gray-500 mt-1">Auto-compound yields</p>
        </Card>
      </div>

      {view === 'config' ? (
        <div className="animate-fadeIn">
          <Card className="p-6 mb-6 border-l-4 border-indigo-500">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Set Your Risk Tolerance
            </h3>
            <p className="text-sm text-gray-600">
              Choose your risk level, and let AI select the optimal strategy for current market conditions.
            </p>
          </Card>

          {creatingAgent ? (
            <Card className="p-12">
              <div className="text-center">
                <div className="inline-block h-12 w-12 animate-spin rounded-full border-4 border-solid border-indigo-600 border-r-transparent mb-4"></div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">
                  AI is Analyzing Market...
                </h3>
                <p className="text-gray-600">
                  Analyzing volatility, liquidity, and market conditions to select optimal strategy.
                </p>
              </div>
            </Card>
          ) : (
            <RiskSelector onRiskSelected={handleRiskSelected} />
          )}
        </div>
      ) : view === 'ai-decision' ? (
        <div className="animate-fadeIn space-y-6">
          <Card className="p-6 border-l-4 border-purple-500 bg-purple-50">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              AI Decision Complete
            </h3>
            <p className="text-sm text-gray-700">
              Review the AI's strategy selection and reasoning below. Start the agent when ready.
            </p>
          </Card>

          {aiDecision && <AIThinkingDisplay aiDecision={aiDecision} />}

          <div className="flex gap-4 justify-center">
            <Button
              variant="outline"
              onClick={() => {
                setView('config');
                setAiDecision(null);
                setCreatingAgent(false);
              }}
            >
              <ArrowLeft className="mr-2 h-4 w-4" />
              Choose Different Risk Level
            </Button>
            <Button
              onClick={handleStartAgentFromDecision}
              size="lg"
              className="bg-gradient-to-r from-green-600 to-emerald-600 hover:from-green-700 hover:to-emerald-700"
            >
              <TrendingUp className="mr-2 h-5 w-5" />
              Start AI Agent
            </Button>
          </div>
        </div>
      ) : (
        <div className="animate-fadeIn">
          {!selectedCredential ? (
            <Card className="p-8">
              <div className="text-center max-w-md mx-auto">
                <Bot className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                <h3 className="text-xl font-semibold text-gray-900 mb-2">
                  No Active Agents
                </h3>
                <p className="text-gray-600 mb-6">
                  Configure a trading strategy to start your first AI agent.
                </p>
                <Button onClick={() => setView('config')} size="lg">
                  <Plus className="mr-2 h-5 w-5" />
                  Configure Strategy
                </Button>
              </div>
            </Card>
          ) : (
            <AgentDashboard
              credentialId={selectedCredential}
              onStart={handleAgentStart}
              onStop={handleAgentStop}
            />
          )}
        </div>
      )}

      <Card className="p-6 bg-gradient-to-r from-gray-50 to-blue-50">
        <h4 className="font-semibold text-gray-900 mb-3">How It Works</h4>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-sm">
          <div>
            <p className="font-medium text-gray-900 mb-2">Strategy Selection</p>
            <ul className="text-gray-700 space-y-1 text-xs">
              <li>• <strong>DCA:</strong> Dollar-cost averaging</li>
              <li>• <strong>Grid:</strong> Profit from price ranges</li>
              <li>• <strong>Arbitrage:</strong> Exploit price differences</li>
              <li>• <strong>Yield:</strong> Auto-compound yields (10-45% APY)</li>
            </ul>
          </div>
          <div>
            <p className="font-medium text-gray-900 mb-2">Supported DEX</p>
            <ul className="text-gray-700 space-y-1 text-xs">
              <li>• <strong>xExchange:</strong> Largest MultiversX DEX</li>
              <li>• <strong>Real-time data:</strong> Live GraphQL API</li>
              <li>• <strong>Strategies:</strong> DCA, Grid, Arbitrage, Yield</li>
              <li>• <strong>Performance:</strong> 6-second block time</li>
            </ul>
          </div>
        </div>
      </Card>
    </div>
  );
}
