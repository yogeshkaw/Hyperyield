'use client';

import React from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';
import {
  TrendingUp,
  DollarSign,
  AlertTriangle,
  CheckCircle,
  XCircle,
  Activity,
  BarChart3,
} from 'lucide-react';

interface ThresholdLimit {
  current: number;
  limit: number;
  unit: string;
  label: string;
}

interface ThresholdStatusProps {
  thresholds: {
    tradeSize?: ThresholdLimit;
    dailyVolume?: ThresholdLimit;
    slippage?: ThresholdLimit;
    stopLoss?: ThresholdLimit;
  };
  className?: string;
}

export function ThresholdStatus({ thresholds, className }: ThresholdStatusProps) {
  const getUsagePercentage = (current: number, limit: number) => {
    return Math.min((current / limit) * 100, 100);
  };

  const getStatusColor = (percentage: number) => {
    if (percentage < 50) return 'green';
    if (percentage < 80) return 'yellow';
    return 'red';
  };

  const getStatusIcon = (percentage: number) => {
    if (percentage < 50) return CheckCircle;
    if (percentage < 80) return AlertTriangle;
    return XCircle;
  };

  const renderThresholdBar = (
    label: string,
    current: number,
    limit: number,
    unit: string,
    icon: React.ElementType
  ) => {
    const percentage = getUsagePercentage(current, limit);
    const statusColor = getStatusColor(percentage);
    const StatusIcon = getStatusIcon(percentage);

    return (
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            {React.createElement(icon, { className: 'h-4 w-4 text-gray-600' })}
            <span className="text-sm font-medium text-gray-900">{label}</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-sm font-mono text-gray-700">
              {current.toLocaleString()} / {limit.toLocaleString()} {unit}
            </span>
            <StatusIcon
              className={cn(
                'h-4 w-4',
                statusColor === 'green' && 'text-green-600',
                statusColor === 'yellow' && 'text-yellow-600',
                statusColor === 'red' && 'text-red-600'
              )}
            />
          </div>
        </div>

        <div className="relative w-full h-3 bg-gray-200 rounded-full overflow-hidden">
          <div
            className={cn(
              'absolute left-0 top-0 h-full transition-all duration-500 rounded-full',
              statusColor === 'green' && 'bg-gradient-to-r from-green-400 to-green-600',
              statusColor === 'yellow' && 'bg-gradient-to-r from-yellow-400 to-yellow-600',
              statusColor === 'red' && 'bg-gradient-to-r from-red-400 to-red-600'
            )}
            style={{ width: `${percentage}%` }}
          />
          <div className="absolute inset-0 flex items-center justify-center">
            <span className="text-xs font-bold text-gray-700 drop-shadow-sm">
              {percentage.toFixed(1)}%
            </span>
          </div>
        </div>

        {percentage >= 90 && (
          <div className="flex items-center gap-2 text-xs text-red-700 bg-red-50 p-2 rounded">
            <AlertTriangle className="h-3 w-3" />
            <span>Near limit - Consider adjusting thresholds</span>
          </div>
        )}
      </div>
    );
  };

  return (
    <Card className={cn('overflow-hidden', className)}>
      <CardHeader className="bg-gradient-to-r from-purple-500 to-pink-600 text-white">
        <CardTitle className="flex items-center gap-2">
          <BarChart3 className="h-5 w-5" />
          Threshold Status Monitor
        </CardTitle>
        <CardDescription className="text-purple-100">
          Real-time tracking of trading limits and usage
        </CardDescription>
      </CardHeader>

      <CardContent className="p-6 space-y-6">
        {thresholds.tradeSize && renderThresholdBar(
          'Trade Size',
          thresholds.tradeSize.current,
          thresholds.tradeSize.limit,
          thresholds.tradeSize.unit,
          DollarSign
        )}

        {thresholds.dailyVolume && renderThresholdBar(
          'Daily Volume',
          thresholds.dailyVolume.current,
          thresholds.dailyVolume.limit,
          thresholds.dailyVolume.unit,
          TrendingUp
        )}

        {thresholds.slippage && renderThresholdBar(
          'Slippage Tolerance',
          thresholds.slippage.current,
          thresholds.slippage.limit,
          thresholds.slippage.unit,
          Activity
        )}

        {thresholds.stopLoss && renderThresholdBar(
          'Stop Loss Triggered',
          thresholds.stopLoss.current,
          thresholds.stopLoss.limit,
          thresholds.stopLoss.unit,
          AlertTriangle
        )}

        {/* Summary Stats */}
        <div className="pt-4 border-t grid grid-cols-3 gap-3">
          <div className="bg-green-50 p-3 rounded-lg border border-green-200">
            <div className="flex items-center gap-2 mb-1">
              <CheckCircle className="h-4 w-4 text-green-600" />
              <span className="text-xs text-green-700 font-medium">Safe</span>
            </div>
            <p className="text-2xl font-bold text-green-900">
              {Object.values(thresholds).filter(t =>
                t && getUsagePercentage(t.current, t.limit) < 50
              ).length}
            </p>
          </div>

          <div className="bg-yellow-50 p-3 rounded-lg border border-yellow-200">
            <div className="flex items-center gap-2 mb-1">
              <AlertTriangle className="h-4 w-4 text-yellow-600" />
              <span className="text-xs text-yellow-700 font-medium">Warning</span>
            </div>
            <p className="text-2xl font-bold text-yellow-900">
              {Object.values(thresholds).filter(t => {
                if (!t) return false;
                const pct = getUsagePercentage(t.current, t.limit);
                return pct >= 50 && pct < 80;
              }).length}
            </p>
          </div>

          <div className="bg-red-50 p-3 rounded-lg border border-red-200">
            <div className="flex items-center gap-2 mb-1">
              <XCircle className="h-4 w-4 text-red-600" />
              <span className="text-xs text-red-700 font-medium">Critical</span>
            </div>
            <p className="text-2xl font-bold text-red-900">
              {Object.values(thresholds).filter(t =>
                t && getUsagePercentage(t.current, t.limit) >= 80
              ).length}
            </p>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
