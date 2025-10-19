'use client';

import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Slider } from '@/components/ui/slider';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';
import {
  Settings,
  DollarSign,
  TrendingDown,
  AlertTriangle,
  Shield,
  Gauge,
  Info,
  Save,
  RotateCcw,
  CheckCircle2,
} from 'lucide-react';

interface TradingThresholds {
  minTradeSize: number;
  maxTradeSize: number;
  maxDailyVolume: number;
  maxSlippage: number;
  stopLoss: number;
  maxLeverage: number;
  allowedProtocols: string[];
  allowedTokens: string[];
}

interface AgentConfigurationProps {
  credentialId: string | null;
  agentId?: string;
  onConfigSaved?: (config: TradingThresholds) => void;
}

const DEFAULT_CONFIG: TradingThresholds = {
  minTradeSize: 10,
  maxTradeSize: 1000,
  maxDailyVolume: 10000,
  maxSlippage: 1.0,
  stopLoss: 5.0,
  maxLeverage: 1.0,
  allowedProtocols: ['xexchange', 'ashswap', 'onedex'],
  allowedTokens: ['EGLD', 'USDC', 'WEGLD', 'MEX'],
};

const RISK_LEVELS = {
  low: { maxTradeSize: 500, maxSlippage: 0.5, stopLoss: 3.0, color: 'green' },
  medium: { maxTradeSize: 2000, maxSlippage: 1.5, stopLoss: 5.0, color: 'yellow' },
  high: { maxTradeSize: 5000, maxSlippage: 3.0, stopLoss: 10.0, color: 'red' },
};

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export function AgentConfiguration({
  credentialId,
  agentId,
  onConfigSaved,
}: AgentConfigurationProps) {
  const [config, setConfig] = useState<TradingThresholds>(DEFAULT_CONFIG);
  const [isSaving, setIsSaving] = useState(false);
  const [saveStatus, setSaveStatus] = useState<'idle' | 'success' | 'error'>('idle');
  const [showAdvanced, setShowAdvanced] = useState(false);

  const getRiskLevel = () => {
    if (config.maxTradeSize <= RISK_LEVELS.low.maxTradeSize &&
        config.maxSlippage <= RISK_LEVELS.low.maxSlippage) {
      return 'low';
    }
    if (config.maxTradeSize <= RISK_LEVELS.medium.maxTradeSize &&
        config.maxSlippage <= RISK_LEVELS.medium.maxSlippage) {
      return 'medium';
    }
    return 'high';
  };

  const riskLevel = getRiskLevel();

  const applyPreset = (preset: 'low' | 'medium' | 'high') => {
    setConfig({
      ...config,
      maxTradeSize: RISK_LEVELS[preset].maxTradeSize,
      maxSlippage: RISK_LEVELS[preset].maxSlippage,
      stopLoss: RISK_LEVELS[preset].stopLoss,
      maxDailyVolume: RISK_LEVELS[preset].maxTradeSize * 10,
    });
  };

  const resetToDefaults = () => {
    setConfig(DEFAULT_CONFIG);
    setSaveStatus('idle');
  };

  const handleSave = async () => {
    if (!credentialId) return;

    setIsSaving(true);
    setSaveStatus('idle');

    try {
      const response = await fetch(`${API_BASE}/api/permissions/grant`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          agent_id: agentId || crypto.randomUUID(),
          user_id: credentialId,
          max_trade_size: config.maxTradeSize,
          max_daily_volume: config.maxDailyVolume,
          max_slippage: config.maxSlippage / 100,
          stop_loss: config.stopLoss / 100,
          max_leverage: config.maxLeverage,
          allowed_protocols: config.allowedProtocols,
          allowed_tokens: config.allowedTokens,
          allowed_actions: ['swap', 'provide_liquidity', 'remove_liquidity'],
          duration_hours: 24,
        }),
      });

      if (!response.ok) throw new Error('Failed to save configuration');

      const result = await response.json();
      setSaveStatus('success');
      onConfigSaved?.(config);

      setTimeout(() => setSaveStatus('idle'), 3000);
    } catch (error) {
      console.error('Save configuration error:', error);
      setSaveStatus('error');
    } finally {
      setIsSaving(false);
    }
  };

  const getRiskColor = (level: string) => {
    switch (level) {
      case 'low': return 'text-green-700 bg-green-100 border-green-300';
      case 'medium': return 'text-yellow-700 bg-yellow-100 border-yellow-300';
      case 'high': return 'text-red-700 bg-red-100 border-red-300';
      default: return 'text-gray-700 bg-gray-100 border-gray-300';
    }
  };

  return (
    <Card className="overflow-hidden">
      <CardHeader className="bg-gradient-to-r from-blue-500 to-indigo-600 text-white">
        <CardTitle className="flex items-center gap-2">
          <Settings className="h-6 w-6" />
          Agent Trading Configuration
        </CardTitle>
        <CardDescription className="text-blue-100">
          Set trading thresholds and risk limits for your AI agents
        </CardDescription>
      </CardHeader>

      <CardContent className="p-6 space-y-6">
        {/* Risk Level Indicator */}
        <div className={cn(
          "p-4 rounded-lg border-2 transition-all duration-300",
          getRiskColor(riskLevel)
        )}>
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-2">
              <Shield className="h-5 w-5" />
              <span className="font-semibold">Current Risk Level</span>
            </div>
            <Badge className={cn(
              "uppercase font-bold",
              riskLevel === 'low' && "bg-green-600",
              riskLevel === 'medium' && "bg-yellow-600",
              riskLevel === 'high' && "bg-red-600"
            )}>
              {riskLevel}
            </Badge>
          </div>
          <p className="text-sm opacity-90">
            {riskLevel === 'low' && "Conservative settings with minimal risk exposure"}
            {riskLevel === 'medium' && "Balanced settings for moderate risk tolerance"}
            {riskLevel === 'high' && "Aggressive settings with higher risk exposure"}
          </p>
        </div>

        {/* Quick Presets */}
        <div>
          <Label className="text-sm font-semibold text-gray-900 mb-3 flex items-center gap-2">
            <Gauge className="h-4 w-4" />
            Quick Presets
          </Label>
          <div className="grid grid-cols-3 gap-3">
            {(['low', 'medium', 'high'] as const).map((preset) => (
              <Button
                key={preset}
                variant={riskLevel === preset ? 'default' : 'outline'}
                onClick={() => applyPreset(preset)}
                className={cn(
                  "capitalize",
                  riskLevel === preset && preset === 'low' && "bg-green-600 hover:bg-green-700",
                  riskLevel === preset && preset === 'medium' && "bg-yellow-600 hover:bg-yellow-700",
                  riskLevel === preset && preset === 'high' && "bg-red-600 hover:bg-red-700"
                )}
              >
                {preset} Risk
              </Button>
            ))}
          </div>
        </div>

        {/* Trade Size Limits */}
        <div className="space-y-4">
          <Label className="text-sm font-semibold text-gray-900 flex items-center gap-2">
            <DollarSign className="h-4 w-4" />
            Trade Size Limits (USDC)
          </Label>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label className="text-xs text-gray-600">Minimum per Trade</Label>
              <Input
                type="number"
                value={config.minTradeSize}
                onChange={(e) => setConfig({ ...config, minTradeSize: parseFloat(e.target.value) || 0 })}
                className="text-right font-mono"
              />
            </div>
            <div className="space-y-2">
              <Label className="text-xs text-gray-600">Maximum per Trade</Label>
              <Input
                type="number"
                value={config.maxTradeSize}
                onChange={(e) => setConfig({ ...config, maxTradeSize: parseFloat(e.target.value) || 0 })}
                className="text-right font-mono"
              />
            </div>
          </div>

          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <Label className="text-xs text-gray-600">Max Daily Volume</Label>
              <span className="text-sm font-bold text-gray-900">
                ${config.maxDailyVolume.toLocaleString()}
              </span>
            </div>
            <Slider
              value={[config.maxDailyVolume]}
              onValueChange={(values: number[]) => setConfig({ ...config, maxDailyVolume: values[0] })}
              min={1000}
              max={50000}
              step={1000}
              className="w-full"
            />
            <div className="flex justify-between text-xs text-gray-500">
              <span>$1K</span>
              <span>$50K</span>
            </div>
          </div>
        </div>

        {/* Risk Parameters */}
        <div className="space-y-4">
          <Label className="text-sm font-semibold text-gray-900 flex items-center gap-2">
            <AlertTriangle className="h-4 w-4" />
            Risk Parameters
          </Label>

          <div className="space-y-4 bg-gray-50 p-4 rounded-lg">
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <Label className="text-xs text-gray-600">Max Slippage</Label>
                <span className="text-sm font-bold text-gray-900">
                  {config.maxSlippage.toFixed(1)}%
                </span>
              </div>
              <Slider
                value={[config.maxSlippage]}
                onValueChange={(values: number[]) => setConfig({ ...config, maxSlippage: values[0] })}
                min={0.1}
                max={5.0}
                step={0.1}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-gray-500">
                <span>0.1%</span>
                <span>5.0%</span>
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <Label className="text-xs text-gray-600">Stop Loss</Label>
                <span className="text-sm font-bold text-gray-900">
                  {config.stopLoss.toFixed(1)}%
                </span>
              </div>
              <Slider
                value={[config.stopLoss]}
                onValueChange={(values: number[]) => setConfig({ ...config, stopLoss: values[0] })}
                min={1.0}
                max={20.0}
                step={0.5}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-gray-500">
                <span>1%</span>
                <span>20%</span>
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <Label className="text-xs text-gray-600">Max Leverage</Label>
                <span className="text-sm font-bold text-gray-900">
                  {config.maxLeverage.toFixed(1)}x
                </span>
              </div>
              <Slider
                value={[config.maxLeverage]}
                onValueChange={(values: number[]) => setConfig({ ...config, maxLeverage: values[0] })}
                min={1.0}
                max={5.0}
                step={0.5}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-gray-500">
                <span>1x</span>
                <span>5x</span>
              </div>
            </div>
          </div>
        </div>

        {/* Advanced Settings */}
        <div>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setShowAdvanced(!showAdvanced)}
            className="mb-3"
          >
            <Info className="h-4 w-4 mr-2" />
            {showAdvanced ? 'Hide' : 'Show'} Advanced Settings
          </Button>

          {showAdvanced && (
            <div className="space-y-4 bg-blue-50 p-4 rounded-lg border border-blue-200">
              <div className="space-y-2">
                <Label className="text-xs text-gray-700">Allowed Protocols</Label>
                <div className="flex flex-wrap gap-2">
                  {['xexchange', 'ashswap', 'onedex'].map((protocol) => (
                    <Badge
                      key={protocol}
                      variant={config.allowedProtocols.includes(protocol) ? 'default' : 'outline'}
                      className="cursor-pointer"
                      onClick={() => {
                        setConfig({
                          ...config,
                          allowedProtocols: config.allowedProtocols.includes(protocol)
                            ? config.allowedProtocols.filter(p => p !== protocol)
                            : [...config.allowedProtocols, protocol]
                        });
                      }}
                    >
                      {protocol}
                    </Badge>
                  ))}
                </div>
              </div>

              <div className="space-y-2">
                <Label className="text-xs text-gray-700">Allowed Tokens</Label>
                <div className="flex flex-wrap gap-2">
                  {['EGLD', 'USDC', 'WEGLD', 'MEX', 'UTK'].map((token) => (
                    <Badge
                      key={token}
                      variant={config.allowedTokens.includes(token) ? 'default' : 'outline'}
                      className="cursor-pointer"
                      onClick={() => {
                        setConfig({
                          ...config,
                          allowedTokens: config.allowedTokens.includes(token)
                            ? config.allowedTokens.filter(t => t !== token)
                            : [...config.allowedTokens, token]
                        });
                      }}
                    >
                      {token}
                    </Badge>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Warning Messages */}
        {riskLevel === 'high' && (
          <div className="bg-red-50 border border-red-300 rounded-lg p-4 flex items-start gap-3">
            <AlertTriangle className="h-5 w-5 text-red-600 flex-shrink-0 mt-0.5" />
            <div className="text-sm text-red-800">
              <p className="font-semibold mb-1">High Risk Configuration</p>
              <p className="text-xs">
                These settings allow aggressive trading with higher risk exposure.
                Ensure you understand the potential for significant losses.
              </p>
            </div>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex items-center gap-3 pt-4 border-t">
          <Button
            onClick={handleSave}
            disabled={!credentialId || isSaving}
            className="flex-1 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700"
          >
            {isSaving ? (
              <>Saving...</>
            ) : saveStatus === 'success' ? (
              <>
                <CheckCircle2 className="h-4 w-4 mr-2" />
                Saved!
              </>
            ) : (
              <>
                <Save className="h-4 w-4 mr-2" />
                Save Configuration
              </>
            )}
          </Button>
          <Button
            variant="outline"
            onClick={resetToDefaults}
            disabled={isSaving}
          >
            <RotateCcw className="h-4 w-4 mr-2" />
            Reset
          </Button>
        </div>

        {saveStatus === 'error' && (
          <div className="bg-red-50 border border-red-300 rounded-lg p-3 text-sm text-red-800">
            Failed to save configuration. Please try again.
          </div>
        )}
      </CardContent>
    </Card>
  );
}
