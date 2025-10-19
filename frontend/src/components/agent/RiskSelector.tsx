'use client';

import { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Shield, TrendingUp, Flame, Info, Brain, ArrowRight } from 'lucide-react';

type RiskLevel = 'low' | 'medium' | 'high';

interface RiskSelectorProps {
  onRiskSelected: (riskLevel: RiskLevel) => void;
}

interface RiskOption {
  level: RiskLevel;
  name: string;
  description: string;
  icon: any;
  color: string;
  bgColor: string;
  borderColor: string;
  strategies: string[];
  expectedReturn: string;
  characteristics: string[];
}

const riskOptions: RiskOption[] = [
  {
    level: 'low',
    name: 'Conservative',
    description: 'Capital preservation focus with steady, predictable returns',
    icon: Shield,
    color: 'text-[#0a7ea4]',
    bgColor: 'bg-[#0a7ea4]/5',
    borderColor: 'border-[#0a7ea4]',
    strategies: ['DCA', 'Yield Optimizer (Established Pools)'],
    expectedReturn: '5-15% APY',
    characteristics: [
      'Smaller position sizes',
      'Established liquidity pools only',
      'Systematic buying approach',
      'Lower volatility exposure'
    ]
  },
  {
    level: 'medium',
    name: 'Balanced',
    description: 'Balanced risk/reward with moderate volatility tolerance',
    icon: TrendingUp,
    color: 'text-[#0f172a]',
    bgColor: 'bg-gradient-to-br from-[#0a7ea4]/5 to-[#d946ef]/5',
    borderColor: 'border-[#0a7ea4]',
    strategies: ['Grid Trading', 'Yield Optimizer', 'Arbitrage (Clear Opportunities)', 'DCA'],
    expectedReturn: '15-35% APY',
    characteristics: [
      'All strategies available',
      'Moderate position sizes',
      'Opportunistic arbitrage',
      'Balanced volatility exposure'
    ]
  },
  {
    level: 'high',
    name: 'Aggressive',
    description: 'Maximum returns with higher risk tolerance',
    icon: Flame,
    color: 'text-[#d946ef]',
    bgColor: 'bg-[#d946ef]/5',
    borderColor: 'border-[#d946ef]',
    strategies: ['Arbitrage (All Opportunities)', 'High-Yield Optimizer', 'Grid Trading (Volatile)'],
    expectedReturn: '35-100%+ APY',
    characteristics: [
      'Larger position sizes',
      'All profitable opportunities',
      'High-yield pools accepted',
      'Higher volatility exposure'
    ]
  }
];

export function RiskSelector({ onRiskSelected }: RiskSelectorProps) {
  const [selectedRisk, setSelectedRisk] = useState<RiskLevel | null>(null);
  const [showDetails, setShowDetails] = useState<RiskLevel | null>(null);

  const handleRiskSelect = (riskLevel: RiskLevel) => {
    setSelectedRisk(riskLevel);
  };

  const handleConfigure = () => {
    if (!selectedRisk) return;
    onRiskSelected(selectedRisk);
  };

  return (
    <div className="space-y-6">
      {/* AI Selection Banner - Apple Style */}
      <div className="apple-glass rounded-[28px] p-8 border border-black/5 animate-appleFadeIn">
        <div className="flex items-start gap-4">
          <div className="p-4 bg-gradient-to-br from-[#0a7ea4] to-[#d946ef] rounded-2xl">
            <Brain className="h-8 w-8 text-[#0f172a]" />
          </div>
          <div className="flex-1">
            <h3 className="text-apple-headline text-[#0f172a] mb-3">AI-Powered Strategy Selection</h3>
            <p className="text-apple-body text-[#636366] mb-4">
              Choose your risk tolerance, and our AI will autonomously:
            </p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <div className="flex items-center gap-2 text-apple-caption text-[#0f172a]">
                <div className="w-1.5 h-1.5 bg-[#0a7ea4] rounded-full"></div>
                <span>Analyze market conditions in real-time</span>
              </div>
              <div className="flex items-center gap-2 text-apple-caption text-[#0f172a]">
                <div className="w-1.5 h-1.5 bg-[#0a7ea4] rounded-full"></div>
                <span>Select optimal strategy dynamically</span>
              </div>
              <div className="flex items-center gap-2 text-apple-caption text-[#0f172a]">
                <div className="w-1.5 h-1.5 bg-[#0a7ea4] rounded-full"></div>
                <span>Adjust parameters automatically</span>
              </div>
              <div className="flex items-center gap-2 text-apple-caption text-[#0f172a]">
                <div className="w-1.5 h-1.5 bg-[#0a7ea4] rounded-full"></div>
                <span>Explain complete reasoning process</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Risk Level Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {riskOptions.map((option) => {
          const Icon = option.icon;
          const isSelected = selectedRisk === option.level;
          const isExpanded = showDetails === option.level;

          return (
            <div
              key={option.level}
              className={`apple-card apple-interactive cursor-pointer animate-appleFadeIn ${
                isSelected
                  ? `ring-2 ${option.borderColor} ${option.bgColor}`
                  : ''
              }`}
              style={{ animationDelay: `${option.level === 'low' ? '0s' : option.level === 'medium' ? '0.1s' : '0.2s'}` }}
              onClick={() => handleRiskSelect(option.level)}
            >
              <div className="space-y-4">
                {/* Header */}
                <div className="flex items-start justify-between">
                  <div className={`p-3 rounded-xl ${isSelected ? `bg-gradient-to-br from-[#0a7ea4] to-[#d946ef]` : 'bg-[#f5f5f7]'}`}>
                    <Icon className={`h-7 w-7 ${isSelected ? 'text-[#0f172a]' : option.color}`} />
                  </div>
                  {isSelected && (
                    <div className="w-7 h-7 rounded-full bg-gradient-to-br from-[#0a7ea4] to-[#d946ef] flex items-center justify-center animate-appleScaleIn">
                      <svg className="w-4 h-4 text-[#0f172a]" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                      </svg>
                    </div>
                  )}
                </div>

                {/* Title & Description */}
                <div>
                  <h3 className="font-semibold text-lg text-[#0f172a] tracking-tight">{option.name}</h3>
                  <p className="text-apple-caption text-[#636366] mt-1">{option.description}</p>
                </div>

                {/* Expected Return */}
                <div className={`p-3 rounded-xl ${option.bgColor}`}>
                  <p className="text-apple-caption uppercase tracking-wide text-[#8e8e93] mb-1">Expected Return</p>
                  <p className="text-xl font-semibold text-[#0f172a] tracking-tight">{option.expectedReturn}</p>
                </div>

                {/* AI Will Use */}
                <div>
                  <p className="text-apple-caption font-medium text-[#0f172a] mb-2">AI May Select:</p>
                  <div className="space-y-1">
                    {option.strategies.map((strategy, idx) => (
                      <div key={idx} className="text-apple-caption text-[#636366] flex items-center gap-2">
                        <span className="w-1 h-1 rounded-full bg-[#0a7ea4]"></span>
                        {strategy}
                      </div>
                    ))}
                  </div>
                </div>

                {/* Expand Details */}
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    setShowDetails(isExpanded ? null : option.level);
                  }}
                  className="text-apple-caption text-[#0a7ea4] hover:text-[#1a95c8] flex items-center gap-1 transition-apple"
                >
                  <Info className="h-3 w-3" />
                  {isExpanded ? 'Hide' : 'Show'} characteristics
                </button>

                {/* Expanded Details */}
                {isExpanded && (
                  <div className="mt-3 pt-3 border-t border-[#d2d2d7] animate-appleSlideUp">
                    <p className="text-apple-caption font-medium text-[#0f172a] mb-2">Characteristics:</p>
                    <ul className="space-y-1">
                      {option.characteristics.map((char, idx) => (
                        <li key={idx} className="text-apple-caption text-[#636366]">• {char}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Configuration Info */}
      {selectedRisk && (
        <div className="apple-glass rounded-[28px] p-8 border border-black/5 animate-appleSlideUp">
          <div className="flex items-start gap-4">
            <div className="p-4 bg-gradient-to-br from-[#0a7ea4] to-[#d946ef] rounded-2xl">
              <Brain className="h-7 w-7 text-[#0f172a]" />
            </div>
            <div className="flex-1">
              <h4 className="text-apple-headline text-[#0f172a] mb-3">Next Step: AI Strategy Selection</h4>
              <p className="text-apple-body text-[#636366] mb-4">
                When you click "Let AI Choose Strategy", our AI will:
              </p>
              <div className="space-y-3">
                {[
                  'Analyze current market conditions (volatility, liquidity, sentiment)',
                  `Score all compatible strategies for your ${riskOptions.find(o => o.level === selectedRisk)?.name} risk level`,
                  'Select the best strategy with highest confidence',
                  'Configure optimal parameters for current market',
                  'Show you the complete reasoning and thought process'
                ].map((step, index) => (
                  <div key={index} className="flex items-start gap-3 animate-appleFadeIn" style={{animationDelay: `${index * 0.05}s`}}>
                    <div className="flex-shrink-0 w-7 h-7 bg-gradient-to-br from-[#0a7ea4] to-[#d946ef] rounded-full flex items-center justify-center text-[#0f172a] text-sm font-semibold">
                      {index + 1}
                    </div>
                    <p className="text-apple-caption text-[#0f172a] flex-1">{step}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Action Button */}
      {selectedRisk && (
        <div className="flex justify-center animate-appleScaleIn">
          <button
            onClick={handleConfigure}
            className="apple-button apple-button-primary apple-interactive apple-glow-blue px-12 py-4 text-lg font-semibold"
          >
            <Brain className="mr-3 h-6 w-6" />
            Let AI Choose Strategy
            <ArrowRight className="ml-3 h-6 w-6" />
          </button>
        </div>
      )}
    </div>
  );
}
