'use client';

import { useEffect, useState } from 'react';
import { agentAPI, permissionsAPI } from '@/lib/api-client';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { useRouter } from 'next/navigation';
import {
  Shield,
  Bot,
  TrendingUp,
  DollarSign,
  ChevronRight,
  Sparkles
} from 'lucide-react';

interface Stats {
  totalPermissions: number;
  activeAgents: number;
  totalTrades: number;
  totalPnL: number;
}

export default function DashboardPage() {
  const router = useRouter();
  const [stats, setStats] = useState<Stats>({
    totalPermissions: 0,
    activeAgents: 0,
    totalTrades: 0,
    totalPnL: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const [permissions, sessions] = await Promise.all([
        permissionsAPI.list().catch(() => []),
        agentAPI.sessions().catch(() => []),
      ]);

      const activeAgents = sessions.filter((s: any) => s.status === 'running').length;
      const totalTrades = sessions.reduce((acc: number, s: any) => acc + (s.trades_executed || 0), 0);
      const totalPnL = sessions.reduce((acc: number, s: any) => acc + (s.total_pnl || 0), 0);

      setStats({
        totalPermissions: permissions.length,
        activeAgents,
        totalTrades,
        totalPnL,
      });
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-8 animate-fadeIn">
        <div className="space-y-3">
          <div className="h-12 w-96 skeleton rounded-xl"></div>
          <div className="h-6 w-72 skeleton rounded-lg"></div>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-32 skeleton rounded-2xl"></div>
          ))}
        </div>
      </div>
    );
  }

  const statCards = [
    {
      title: 'Active Permissions',
      value: stats.totalPermissions,
      icon: Shield,
      gradient: 'from-[#0a7ea4] to-[#1a95c8]',
      bgColor: 'bg-[#0a7ea4]/5',
    },
    {
      title: 'Active Agents',
      value: stats.activeAgents,
      icon: Bot,
      gradient: 'from-[#0a7ea4] to-[#d946ef]',
      bgColor: 'bg-gradient-to-br from-[#0a7ea4]/5 to-[#d946ef]/5',
    },
    {
      title: 'Total Trades',
      value: stats.totalTrades,
      icon: TrendingUp,
      gradient: 'from-[#d946ef] to-[#e64da8]',
      bgColor: 'bg-[#d946ef]/5',
    },
    {
      title: 'Total P&L',
      value: `$${stats.totalPnL.toFixed(2)}`,
      icon: DollarSign,
      gradient: stats.totalPnL >= 0 ? 'from-[#0a7ea4] to-[#1a95c8]' : 'from-red-500 to-red-600',
      bgColor: stats.totalPnL >= 0 ? 'bg-[#0a7ea4]/5' : 'bg-red-500/5',
    },
  ];

  return (
    <div className="space-y-8">
      {/* Apple Hero Section */}
      <div className="relative overflow-hidden">
        <div className="apple-glass rounded-[28px] p-12 border border-black/5">
          <div className="max-w-3xl">
            <div className="inline-flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-[#0a7ea4]/10 to-[#d946ef]/10 rounded-full mb-6 border border-[#0a7ea4]/20">
              <Sparkles className="h-4 w-4 text-[#0a7ea4]" />
              <span className="text-sm font-medium text-[#0f172a]">AI-Powered Trading Platform</span>
            </div>

            <h1 className="text-apple-title text-[#0f172a] mb-4">
              Welcome to HyperYield
            </h1>
            <p className="text-apple-body text-[#636366] max-w-2xl mb-8">
              Your intelligent DeFi trading platform. Autonomous agents executing strategies with precision and transparency.
            </p>

            <div className="flex gap-4">
              <button
                onClick={() => router.push('/dashboard/agents')}
                className="apple-button apple-button-primary apple-interactive apple-glow-blue"
              >
                <Bot className="mr-2 h-5 w-5" />
                Launch AI Agent
                <ChevronRight className="ml-1 h-5 w-5" />
              </button>
              <button
                onClick={() => router.push('/dashboard/permissions')}
                className="apple-button apple-button-secondary apple-interactive"
              >
                <Shield className="mr-2 h-5 w-5" />
                Grant Permission
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Apple Stats Grid */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {statCards.map((stat, index) => {
          const Icon = stat.icon;
          return (
            <div
              key={stat.title}
              className="apple-card apple-interactive cursor-pointer animate-fadeIn"
              style={{ animationDelay: `${index * 0.05}s` }}
            >
              <div className={`inline-flex p-3 rounded-xl bg-gradient-to-br ${stat.gradient} mb-4`}>
                <Icon className="h-5 w-5 text-[#0f172a]" />
              </div>
              <div className="text-apple-caption uppercase tracking-wide mb-1">{stat.title}</div>
              <div className="text-3xl font-semibold text-[#0f172a] tracking-tight">
                {stat.value}
              </div>
            </div>
          );
        })}
      </div>

      {/* Apple Action Cards */}
      <div className="grid gap-4 lg:grid-cols-2">
        {/* Quick Actions */}
        <div className="apple-card apple-interactive animate-slideIn">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-apple-headline text-[#0f172a]">Quick Actions</h3>
          </div>

          <div className="space-y-3">
            <button
              onClick={() => router.push('/dashboard/permissions')}
              className="w-full apple-glass-dark rounded-2xl p-5 flex items-center justify-between group transition-apple hover:scale-[1.02] border border-[#0f172a]/10"
            >
              <div className="flex items-center gap-4">
                <div className="p-3 bg-gradient-to-br from-[#0a7ea4] to-[#1a95c8] rounded-xl">
                  <Shield className="h-5 w-5 text-[#0f172a]" />
                </div>
                <div className="text-left">
                  <div className="font-semibold text-[#0f172a]">Grant Permission</div>
                  <div className="text-sm text-[#0f172a]/60">Allow AI agents to trade</div>
                </div>
              </div>
              <ChevronRight className="h-5 w-5 text-[#0f172a]/40 group-hover:text-[#0f172a]/80 group-hover:translate-x-1 transition-all" />
            </button>

            <button
              onClick={() => router.push('/dashboard/agents')}
              className="w-full apple-glass rounded-2xl p-5 flex items-center justify-between group transition-apple hover:scale-[1.02]"
            >
              <div className="flex items-center gap-4">
                <div className="p-3 bg-gradient-to-br from-[#0a7ea4] to-[#d946ef] rounded-xl">
                  <Bot className="h-5 w-5 text-[#0f172a]" />
                </div>
                <div className="text-left">
                  <div className="font-semibold text-[#0f172a]">Configure AI Agent</div>
                  <div className="text-sm text-[#636366]">Set up your trading strategy</div>
                </div>
              </div>
              <ChevronRight className="h-5 w-5 text-[#636366] group-hover:text-[#0f172a] group-hover:translate-x-1 transition-all" />
            </button>

            <button
              onClick={() => router.push('/dashboard/trading')}
              className="w-full apple-glass rounded-2xl p-5 flex items-center justify-between group transition-apple hover:scale-[1.02]"
            >
              <div className="flex items-center gap-4">
                <div className="p-3 bg-gradient-to-br from-[#d946ef] to-[#e64da8] rounded-xl">
                  <TrendingUp className="h-5 w-5 text-[#0f172a]" />
                </div>
                <div className="text-left">
                  <div className="font-semibold text-[#0f172a]">View Trading Activity</div>
                  <div className="text-sm text-[#636366]">Monitor your trades</div>
                </div>
              </div>
              <ChevronRight className="h-5 w-5 text-[#636366] group-hover:text-[#0f172a] group-hover:translate-x-1 transition-all" />
            </button>
          </div>
        </div>

        {/* Getting Started */}
        <div className="apple-card apple-interactive animate-slideIn" style={{animationDelay: '0.1s'}}>
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-apple-headline text-[#0f172a]">Getting Started</h3>
          </div>

          <div className="space-y-4">
            {[
              { step: '1', text: 'Grant permission to an AI agent', icon: Shield },
              { step: '2', text: 'Choose your risk tolerance level', icon: Bot },
              { step: '3', text: 'Let AI select optimal strategy', icon: Sparkles },
              { step: '4', text: 'Monitor performance in real-time', icon: TrendingUp },
            ].map((item, index) => {
              const Icon = item.icon;
              return (
                <div
                  key={item.step}
                  className="flex items-center gap-4 p-4 rounded-xl bg-[#f5f5f7] transition-apple hover:bg-[#e8e8ed] cursor-pointer animate-fadeIn"
                  style={{ animationDelay: `${index * 0.05}s` }}
                >
                  <div className="flex-shrink-0 w-8 h-8 bg-gradient-to-br from-[#0a7ea4] to-[#d946ef] rounded-lg flex items-center justify-center text-[#0f172a] text-sm font-semibold">
                    {item.step}
                  </div>
                  <div className="flex items-center gap-3 flex-1">
                    <Icon className="h-4 w-4 text-[#636366]" />
                    <p className="text-[#0f172a] font-medium text-[15px]">{item.text}</p>
                  </div>
                  <ChevronRight className="h-4 w-4 text-[#c7c7cc]" />
                </div>
              );
            })}
          </div>

          <div className="mt-6 p-5 bg-gradient-to-br from-[#0a7ea4] to-[#d946ef] rounded-2xl">
            <div className="flex items-start gap-3">
              <Sparkles className="h-5 w-5 text-[#0f172a] flex-shrink-0 mt-0.5" />
              <div>
                <p className="font-semibold text-[#0f172a] mb-1">New Feature</p>
                <p className="text-sm text-[#0f172a]/90 leading-relaxed">
                  AI now selects strategies based on your risk tolerance and real-time market conditions
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Apple Features */}
      <div className="grid gap-4 md:grid-cols-3">
        {[
          {
            title: 'AI-Powered',
            description: 'Intelligent agents analyze market conditions 24/7',
            icon: Bot,
          },
          {
            title: 'Risk Management',
            description: 'Built-in constraints protect your investments',
            icon: Shield,
          },
          {
            title: 'Automated Trading',
            description: 'Execute strategies without manual intervention',
            icon: TrendingUp,
          },
        ].map((feature, index) => {
          const Icon = feature.icon;
          return (
            <div
              key={feature.title}
              className="apple-card apple-interactive cursor-pointer animate-scaleIn"
              style={{ animationDelay: `${index * 0.05}s` }}
            >
              <div className="p-3 bg-gradient-to-br from-[#0a7ea4]/10 to-[#d946ef]/10 rounded-xl inline-flex mb-4">
                <Icon className="h-6 w-6 text-[#0a7ea4]" />
              </div>
              <h4 className="font-semibold text-[#0f172a] mb-2 text-[17px]">{feature.title}</h4>
              <p className="text-[15px] text-[#636366] leading-relaxed">{feature.description}</p>
            </div>
          );
        })}
      </div>
    </div>
  );
}
