'use client';

import { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { usePriceHistory } from '@/hooks/useXExchange';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart } from 'recharts';
import { format } from 'date-fns';

interface PriceChartProps {
  tokenId: string;
  tokenSymbol?: string;
}

type TimeInterval = '1m' | '5m' | '1h' | '1d' | '1w' | '1M';

const timeIntervals: { label: string; value: TimeInterval }[] = [
  { label: '1m', value: '1m' },
  { label: '5m', value: '5m' },
  { label: '1h', value: '1h' },
  { label: '1d', value: '1d' },
  { label: '1w', value: '1w' },
  { label: '1M', value: '1M' },
];

export function PriceChart({ tokenId, tokenSymbol }: PriceChartProps) {
  const [interval, setInterval] = useState<TimeInterval>('1h');
  // Use 31 data points for 1M (30 days), 100 for others
  const limit = interval === '1M' ? 31 : 100;
  const { history, loading, error } = usePriceHistory(tokenId, interval, limit);

  const formatXAxis = (timestamp: string) => {
    const date = new Date(timestamp);
    if (interval === '1M' || interval === '1w' || interval === '1d') {
      return format(date, 'MMM dd');
    } else if (interval === '1h') {
      return format(date, 'HH:mm');
    } else {
      return format(date, 'HH:mm:ss');
    }
  };

  const formatPrice = (value: number) => {
    if (value < 0.01) {
      return `$${value.toFixed(6)}`;
    } else if (value < 1) {
      return `$${value.toFixed(4)}`;
    } else {
      return `$${value.toFixed(2)}`;
    }
  };

  const currentPrice = history.length > 0 ? history[history.length - 1].price : null;
  const firstPrice = history.length > 0 ? history[0].price : null;
  const priceChange = currentPrice && firstPrice
    ? ((currentPrice - firstPrice) / firstPrice) * 100
    : 0;
  const isPositive = priceChange >= 0;

  if (error) {
    return (
      <Card className="p-6 bg-red-50 border-red-200">
        <div className="flex items-center justify-center gap-3 p-8">
          <div className="text-red-600">
            <svg className="h-8 w-8" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <div>
            <div className="font-semibold text-red-900">Failed to load chart</div>
            <div className="text-sm text-red-700 mt-1">{error}</div>
          </div>
        </div>
      </Card>
    );
  }

  return (
    <Card className="p-6 bg-gradient-to-br from-white to-gray-50 border-2 border-gray-200">
      <div className="flex flex-col gap-4 mb-6">
        <div className="flex items-start justify-between">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <h3 className="text-xl font-bold text-gray-900">
                {tokenSymbol || tokenId} Price
              </h3>
              <span className="text-xs bg-green-100 text-green-700 px-2 py-1 rounded-full font-semibold flex items-center gap-1">
                <div className="w-1.5 h-1.5 bg-green-500 rounded-full animate-pulse"></div>
                LIVE
              </span>
            </div>
            {currentPrice && (
              <div className="flex items-center gap-3">
                <span className="text-3xl font-bold bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">
                  {formatPrice(currentPrice)}
                </span>
                <span className={`text-lg font-semibold px-2 py-1 rounded-lg ${
                  isPositive
                    ? 'text-green-700 bg-green-100'
                    : 'text-red-700 bg-red-100'
                }`}>
                  {isPositive ? '▲' : '▼'} {Math.abs(priceChange).toFixed(2)}%
                </span>
              </div>
            )}
          </div>
        </div>

        <div className="flex gap-2 flex-wrap">
          {timeIntervals.map((item) => (
            <Button
              key={item.value}
              variant={interval === item.value ? 'default' : 'outline'}
              size="sm"
              onClick={() => setInterval(item.value)}
              className={`px-4 py-2 text-sm font-semibold transition-all ${
                interval === item.value
                  ? 'bg-indigo-600 hover:bg-indigo-700 text-white shadow-lg scale-105'
                  : 'hover:bg-gray-100 hover:border-indigo-300'
              }`}
            >
              {item.label}
            </Button>
          ))}
        </div>
      </div>

      {loading ? (
        <div className="h-96 flex items-center justify-center bg-gray-50 rounded-xl">
          <div className="flex flex-col items-center gap-3">
            <div className="w-12 h-12 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin"></div>
            <div className="text-gray-600 font-medium">Loading chart data...</div>
          </div>
        </div>
      ) : history.length === 0 ? (
        <div className="h-96 flex items-center justify-center bg-gray-50 rounded-xl">
          <div className="text-gray-500 font-medium">No data available</div>
        </div>
      ) : (
        <div className="bg-white rounded-xl p-4 border border-gray-200">
          <ResponsiveContainer width="100%" height={380}>
            <AreaChart data={history} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
              <defs>
                <linearGradient id="colorPrice" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={isPositive ? "#4f46e5" : "#ef4444"} stopOpacity={0.4}/>
                  <stop offset="95%" stopColor={isPositive ? "#4f46e5" : "#ef4444"} stopOpacity={0.05}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" vertical={false} />
              <XAxis
                dataKey="timestamp"
                tickFormatter={formatXAxis}
                stroke="#9ca3af"
                style={{ fontSize: '13px', fontWeight: '500' }}
                tick={{ fill: '#6b7280' }}
              />
              <YAxis
                tickFormatter={(value) => formatPrice(value)}
                stroke="#9ca3af"
                style={{ fontSize: '13px', fontWeight: '500' }}
                tick={{ fill: '#6b7280' }}
                width={80}
              />
              <Tooltip
                formatter={(value: number) => [formatPrice(value), 'Price']}
                labelFormatter={(label) => format(new Date(label), 'PPpp')}
                contentStyle={{
                  backgroundColor: '#ffffff',
                  border: '2px solid #e5e7eb',
                  borderRadius: '12px',
                  padding: '12px 16px',
                  boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1)',
                  fontWeight: '600'
                }}
                labelStyle={{
                  color: '#374151',
                  fontWeight: '700',
                  marginBottom: '4px'
                }}
              />
              <Area
                type="monotone"
                dataKey="price"
                stroke={isPositive ? "#4f46e5" : "#ef4444"}
                strokeWidth={3}
                fill="url(#colorPrice)"
                animationDuration={1000}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      )}

      {history.length > 0 && (
        <div className="mt-6 grid grid-cols-3 gap-4">
          <div className="bg-gradient-to-br from-green-50 to-emerald-50 rounded-xl p-4 border border-green-200">
            <div className="text-xs text-gray-600 font-medium mb-1">24h High</div>
            <div className="text-lg font-bold text-green-700">
              {formatPrice(Math.max(...history.map(h => h.price)))}
            </div>
          </div>
          <div className="bg-gradient-to-br from-red-50 to-orange-50 rounded-xl p-4 border border-red-200">
            <div className="text-xs text-gray-600 font-medium mb-1">24h Low</div>
            <div className="text-lg font-bold text-red-700">
              {formatPrice(Math.min(...history.map(h => h.price)))}
            </div>
          </div>
          <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl p-4 border border-blue-200">
            <div className="text-xs text-gray-600 font-medium mb-1">Average</div>
            <div className="text-lg font-bold text-indigo-700">
              {formatPrice(history.reduce((sum, h) => sum + h.price, 0) / history.length)}
            </div>
          </div>
        </div>
      )}
    </Card>
  );
}
