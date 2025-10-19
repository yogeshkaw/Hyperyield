'use client';

import { Card } from '@/components/ui/card';
import { Brain, CheckCircle, TrendingUp, AlertCircle, Info } from 'lucide-react';

interface AIThinkingDisplayProps {
  aiDecision: {
    selected_strategy: string;
    confidence: number;
    risk_level: string;
    reasoning: string;
    thought_process: string[];
    market_snapshot: {
      volatility: number;
      state: string;
      sentiment: string;
      tvl_usd: number;
    };
    risk_constraints: {
      allowed_strategies: string[];
      forbidden_strategies: string[];
      max_trade_size_multiplier: number;
    };
    alternative_strategies: Array<{
      strategy: string;
      score: number;
      reasoning: string;
    }>;
  };
}

export function AIThinkingDisplay({ aiDecision }: AIThinkingDisplayProps) {
  const confidenceColor =
    aiDecision.confidence >= 0.8 ? 'text-green-600' :
    aiDecision.confidence >= 0.6 ? 'text-yellow-600' :
    'text-orange-600';

  const confidenceLabel =
    aiDecision.confidence >= 0.8 ? 'Very High' :
    aiDecision.confidence >= 0.6 ? 'Good' :
    'Moderate';

  return (
    <div className="space-y-6">
      {/* Main Decision Card - Apple Hero Style */}
      <div className="apple-glass rounded-[28px] p-12 border border-black/5 animate-appleFadeIn">
        <div className="flex items-start gap-6">
          <div className="p-5 bg-gradient-to-br from-[#0a7ea4] to-[#d946ef] rounded-2xl">
            <Brain className="h-12 w-12 text-[#0f172a]" />
          </div>
          <div className="flex-1">
            <div className="flex items-center gap-3 mb-4">
              <CheckCircle className="h-7 w-7 text-[#0a7ea4]" />
              <h3 className="text-apple-title text-[#0f172a] tracking-tight">
                {aiDecision.selected_strategy.toUpperCase()}
              </h3>
            </div>
            <p className="text-apple-body text-[#636366] mb-8 leading-relaxed">
              {aiDecision.reasoning}
            </p>
            <div className="flex items-center gap-6">
              <div className="apple-card">
                <p className="text-apple-caption uppercase tracking-wide text-[#8e8e93] mb-2">Confidence</p>
                <div className="flex items-center gap-3">
                  <p className={`text-4xl font-semibold text-[#0f172a] tracking-tight`}>
                    {(aiDecision.confidence * 100).toFixed(0)}%
                  </p>
                  <span className="text-sm font-medium px-3 py-1 bg-gradient-to-r from-[#0a7ea4]/10 to-[#d946ef]/10 rounded-full text-[#0f172a]">
                    {confidenceLabel}
                  </span>
                </div>
              </div>
              <div className="apple-card">
                <p className="text-apple-caption uppercase tracking-wide text-[#8e8e93] mb-2">Risk Level</p>
                <p className="text-4xl font-semibold text-[#0f172a] tracking-tight uppercase">
                  {aiDecision.risk_level}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Market Snapshot */}
      <div className="apple-card apple-interactive animate-appleFadeIn" style={{animationDelay: '0.1s'}}>
        <div className="flex items-center gap-3 mb-6">
          <div className="p-3 bg-gradient-to-br from-[#0a7ea4] to-[#1a95c8] rounded-xl">
            <TrendingUp className="h-6 w-6 text-[#0f172a]" />
          </div>
          <h4 className="text-apple-headline text-[#0f172a]">Market Analysis</h4>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            {
              label: 'Volatility',
              value: `${aiDecision.market_snapshot.volatility.toFixed(1)}%`,
              gradient: 'from-[#d946ef] to-[#e64da8]',
            },
            {
              label: 'Market State',
              value: aiDecision.market_snapshot.state,
              gradient: 'from-[#0a7ea4] to-[#1a95c8]',
            },
            {
              label: 'Sentiment',
              value: aiDecision.market_snapshot.sentiment,
              gradient: 'from-[#0a7ea4] to-[#d946ef]',
            },
            {
              label: 'Total Liquidity',
              value: `$${(aiDecision.market_snapshot.tvl_usd / 1_000_000).toFixed(1)}M`,
              gradient: 'from-[#0a7ea4] to-[#1a95c8]',
            },
          ].map((item, index) => (
            <div
              key={item.label}
              className="relative p-4 bg-[#f5f5f7] rounded-xl transition-apple hover:bg-[#e8e8ed] cursor-pointer animate-appleScaleIn"
              style={{animationDelay: `${index * 0.05}s`}}
            >
              <div className={`absolute top-0 left-0 w-1 h-full bg-gradient-to-b ${item.gradient} rounded-l-xl`}></div>
              <p className="text-apple-caption font-medium text-[#8e8e93] uppercase tracking-wide mb-2">{item.label}</p>
              <p className="text-2xl font-semibold text-[#0f172a] tracking-tight capitalize">
                {item.value}
              </p>
            </div>
          ))}
        </div>
      </div>

      {/* AI Thought Process */}
      <div className="apple-card apple-interactive animate-appleFadeIn" style={{animationDelay: '0.2s'}}>
        <div className="flex items-center gap-3 mb-6">
          <div className="p-3 bg-gradient-to-br from-[#0a7ea4] to-[#d946ef] rounded-xl">
            <Brain className="h-6 w-6 text-[#0f172a]" />
          </div>
          <h4 className="text-apple-headline text-[#0f172a]">AI Reasoning Process</h4>
        </div>
        <div className="space-y-2 bg-[#f5f5f7] p-6 rounded-2xl">
          {aiDecision.thought_process.map((thought, idx) => {
            const isHeader = thought.startsWith('🧠') || thought.startsWith('📊') || thought.startsWith('🎯') || thought.startsWith('✅');
            const isEvaluation = thought.startsWith('🔍');
            const isDetail = thought.startsWith('   ');

            return (
              <div
                key={idx}
                className={`animate-appleFadeIn ${
                  isHeader ? 'font-semibold text-[#0f172a] mt-4 first:mt-0 text-base p-3 bg-white rounded-xl border-l-4 border-[#0a7ea4]' :
                  isEvaluation ? 'font-medium text-[#0f172a] mt-3 ml-4 p-2 bg-white/60 rounded-lg border-l-2 border-[#d946ef]' :
                  isDetail ? 'text-apple-caption text-[#636366] ml-12 py-1' :
                  'text-apple-caption text-[#636366] ml-6'
                }`}
                style={{animationDelay: `${idx * 0.02}s`}}
              >
                {thought}
              </div>
            );
          })}
        </div>
      </div>

      {/* Risk Constraints */}
      <div className="apple-glass rounded-[28px] p-8 border border-black/5 animate-appleFadeIn" style={{animationDelay: '0.3s'}}>
        <div className="flex items-center gap-3 mb-6">
          <div className="p-3 bg-gradient-to-br from-[#0a7ea4] to-[#1a95c8] rounded-xl">
            <AlertCircle className="h-6 w-6 text-[#0f172a]" />
          </div>
          <h4 className="text-apple-headline text-[#0f172a]">Risk Management Rules</h4>
        </div>
        <div className="grid md:grid-cols-2 gap-6">
          <div>
            <p className="text-apple-caption font-medium text-[#0f172a] mb-3">Allowed Strategies:</p>
            <div className="space-y-2">
              {aiDecision.risk_constraints.allowed_strategies.map((strategy, idx) => (
                <div key={idx} className="flex items-center gap-2 text-apple-caption text-[#0f172a]">
                  <CheckCircle className="h-4 w-4 text-[#0a7ea4]" />
                  <span className="capitalize">{strategy}</span>
                </div>
              ))}
            </div>
          </div>
          {aiDecision.risk_constraints.forbidden_strategies.length > 0 && (
            <div>
              <p className="text-apple-caption font-medium text-[#0f172a] mb-3">Forbidden Strategies:</p>
              <div className="space-y-2">
                {aiDecision.risk_constraints.forbidden_strategies.map((strategy, idx) => (
                  <div key={idx} className="flex items-center gap-2 text-apple-caption text-[#8e8e93] line-through">
                    <span className="capitalize">{strategy}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
          <div className="md:col-span-2">
            <p className="text-apple-caption text-[#636366]">
              <strong className="text-[#0f172a]">Position Size Multiplier:</strong> {aiDecision.risk_constraints.max_trade_size_multiplier}x
              {aiDecision.risk_level === 'low' && ' (Conservative)'}
              {aiDecision.risk_level === 'medium' && ' (Balanced)'}
              {aiDecision.risk_level === 'high' && ' (Aggressive)'}
            </p>
          </div>
        </div>
      </div>

      {/* Alternative Strategies */}
      {aiDecision.alternative_strategies.length > 0 && (
        <div className="apple-card apple-interactive animate-appleFadeIn" style={{animationDelay: '0.4s'}}>
          <div className="flex items-center gap-3 mb-6">
            <div className="p-3 bg-gradient-to-br from-[#8e8e93] to-[#636366] rounded-xl">
              <Info className="h-6 w-6 text-[#0f172a]" />
            </div>
            <h4 className="text-apple-headline text-[#0f172a]">Alternative Options Considered</h4>
          </div>
          <div className="space-y-4">
            {aiDecision.alternative_strategies.map((alt, idx) => (
              <div
                key={idx}
                className="border-l-4 border-[#0a7ea4] pl-6 py-4 bg-[#f5f5f7] rounded-r-2xl transition-apple hover:bg-[#e8e8ed] cursor-pointer animate-appleSlideIn"
                style={{animationDelay: `${idx * 0.05}s`}}
              >
                <div className="flex items-center justify-between mb-3">
                  <p className="font-semibold text-lg text-[#0f172a] tracking-tight capitalize">{alt.strategy}</p>
                  <div className="flex items-center gap-2">
                    <div className="h-2 w-24 bg-[#d2d2d7] rounded-full overflow-hidden">
                      <div
                        className="h-full bg-gradient-to-r from-[#0a7ea4] to-[#d946ef] rounded-full"
                        style={{width: `${alt.score * 100}%`}}
                      ></div>
                    </div>
                    <span className="text-sm font-medium text-[#0f172a]">
                      {(alt.score * 100).toFixed(0)}%
                    </span>
                  </div>
                </div>
                <p className="text-apple-caption text-[#636366]">{alt.reasoning}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
