'use client';

import { useState, useEffect, useCallback } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Activity, Zap, TrendingUp, AlertTriangle, Database } from 'lucide-react';

interface PerformanceMetrics {
  timestamp: string;
  api_latency_ms: number;
  transaction_speed: number;
  success_rate: number;
  active_connections: number;
  requests_per_second: number;
  error_rate: number;
  memory_usage_mb?: number;
  cpu_usage_percent?: number;
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export function PerformanceMonitor() {
  const [metrics, setMetrics] = useState<PerformanceMetrics | null>(null);
  const [isMonitoring, setIsMonitoring] = useState(true);
  const [hasMounted, setHasMounted] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchMetrics = useCallback(async () => {
    if (!isMonitoring) return;

    try {
      const response = await fetch(`${API_BASE}/api/performance/metrics/current`);

      if (!response.ok) {
        throw new Error('Failed to fetch metrics');
      }

      const data = await response.json();
      setMetrics(data);
      setError(null);
    } catch (err) {
      console.error('Failed to fetch performance metrics:', err);
      setError(err instanceof Error ? err.message : 'Failed to load metrics');
    }
  }, [isMonitoring]);

  // Set mounted flag on client-side only
  useEffect(() => {
    setHasMounted(true);
  }, []);

  useEffect(() => {
    if (!isMonitoring) return;

    fetchMetrics();
    const interval = setInterval(fetchMetrics, 5000); // Update every 5 seconds

    return () => clearInterval(interval);
  }, [isMonitoring, fetchMetrics]);

  const getLatencyColor = (latency: number) => {
    if (latency < 100) return 'text-green-600';
    if (latency < 300) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getLatencyStatus = (latency: number) => {
    if (latency < 100) return 'Excellent';
    if (latency < 300) return 'Good';
    return 'Slow';
  };

  const getSuccessRateColor = (rate: number) => {
    if (rate >= 98) return 'text-green-600';
    if (rate >= 95) return 'text-yellow-600';
    return 'text-red-600';
  };

  if (error) {
    return (
      <Card className="p-4">
        <div className="flex items-center gap-2 mb-4">
          <Activity className="h-5 w-5 text-red-600" />
          <h3 className="font-semibold text-gray-900">Performance Monitor</h3>
        </div>
        <div className="text-center py-6">
          <p className="text-red-600 text-sm mb-2">{error}</p>
          <p className="text-xs text-gray-500">Make sure backend is running on {API_BASE}</p>
        </div>
      </Card>
    );
  }

  if (!metrics) {
    return (
      <Card className="p-4">
        <div className="flex items-center gap-2 mb-4">
          <Activity className="h-5 w-5 animate-spin text-indigo-600" />
          <h3 className="font-semibold text-gray-900">Performance Monitor</h3>
        </div>
        <div className="text-center py-6 text-gray-500 text-sm">
          Loading metrics...
        </div>
      </Card>
    );
  }

  return (
    <Card className="p-4">
      {/* Header with Live Data Indicator */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <Activity className="h-5 w-5 text-indigo-600" />
          <h3 className="font-semibold text-gray-900">Performance Monitor</h3>
        </div>
        <div className="flex items-center gap-3">
          {/* Live Data Badge */}
          <div className="flex items-center gap-1.5 bg-gradient-to-r from-green-50 to-blue-50 border border-green-200 rounded-full px-2 py-1">
            <div className="h-1.5 w-1.5 bg-green-500 rounded-full animate-pulse" />
            <span className="text-xs font-semibold text-gray-900">Live API Data</span>
          </div>

          {/* Monitor Toggle */}
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setIsMonitoring(!isMonitoring)}
          >
            {isMonitoring ? (
              <div className="flex items-center gap-1 text-green-600">
                <div className="h-2 w-2 bg-green-500 rounded-full animate-pulse" />
                <span className="text-xs">Live</span>
              </div>
            ) : (
              <span className="text-xs text-gray-500">Paused</span>
            )}
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3">
        {/* API Latency */}
        <div className="p-3 bg-gray-50 rounded-lg">
          <div className="flex items-center gap-2 mb-2">
            <Zap className="h-4 w-4 text-yellow-600" />
            <span className="text-xs text-gray-600">API Latency</span>
          </div>
          <div className={`text-2xl font-bold ${getLatencyColor(metrics.api_latency_ms)}`}>
            {metrics.api_latency_ms.toFixed(0)}ms
          </div>
          <div className="text-xs text-gray-500 mt-1">
            {getLatencyStatus(metrics.api_latency_ms)}
          </div>
        </div>

        {/* Transaction Speed */}
        <div className="p-3 bg-gray-50 rounded-lg">
          <div className="flex items-center gap-2 mb-2">
            <TrendingUp className="h-4 w-4 text-blue-600" />
            <span className="text-xs text-gray-600">TX Speed</span>
          </div>
          <div className="text-2xl font-bold text-blue-600">
            {metrics.transaction_speed.toFixed(0)}
          </div>
          <div className="text-xs text-gray-500 mt-1">
            tx/second
          </div>
        </div>

        {/* Success Rate */}
        <div className="p-3 bg-gray-50 rounded-lg">
          <div className="flex items-center gap-2 mb-2">
            <Activity className="h-4 w-4 text-green-600" />
            <span className="text-xs text-gray-600">Success Rate</span>
          </div>
          <div className={`text-2xl font-bold ${getSuccessRateColor(metrics.success_rate)}`}>
            {metrics.success_rate.toFixed(1)}%
          </div>
          <div className="text-xs text-gray-500 mt-1">
            Last 100 operations
          </div>
        </div>

        {/* Active Connections */}
        <div className="p-3 bg-gray-50 rounded-lg">
          <div className="flex items-center gap-2 mb-2">
            <AlertTriangle className="h-4 w-4 text-purple-600" />
            <span className="text-xs text-gray-600">Connections</span>
          </div>
          <div className="text-2xl font-bold text-purple-600">
            {metrics.active_connections}
          </div>
          <div className="text-xs text-gray-500 mt-1">
            Active now
          </div>
        </div>

        {/* Requests Per Second */}
        <div className="p-3 bg-gray-50 rounded-lg">
          <div className="flex items-center gap-2 mb-2">
            <TrendingUp className="h-4 w-4 text-indigo-600" />
            <span className="text-xs text-gray-600">Requests/sec</span>
          </div>
          <div className="text-2xl font-bold text-indigo-600">
            {metrics.requests_per_second.toFixed(1)}
          </div>
          <div className="text-xs text-gray-500 mt-1">
            Current rate
          </div>
        </div>

        {/* Error Rate */}
        <div className="p-3 bg-gray-50 rounded-lg">
          <div className="flex items-center gap-2 mb-2">
            <AlertTriangle className="h-4 w-4 text-orange-600" />
            <span className="text-xs text-gray-600">Error Rate</span>
          </div>
          <div className={`text-2xl font-bold ${metrics.error_rate < 1 ? 'text-green-600' : 'text-orange-600'}`}>
            {metrics.error_rate.toFixed(1)}%
          </div>
          <div className="text-xs text-gray-500 mt-1">
            Failed requests
          </div>
        </div>

        {/* Memory Usage (if available) */}
        {metrics.memory_usage_mb && (
          <div className="p-3 bg-gray-50 rounded-lg">
            <div className="flex items-center gap-2 mb-2">
              <Database className="h-4 w-4 text-cyan-600" />
              <span className="text-xs text-gray-600">Memory</span>
            </div>
            <div className="text-2xl font-bold text-cyan-600">
              {metrics.memory_usage_mb.toFixed(0)}
            </div>
            <div className="text-xs text-gray-500 mt-1">
              MB used
            </div>
          </div>
        )}

        {/* CPU Usage (if available) */}
        {metrics.cpu_usage_percent && (
          <div className="p-3 bg-gray-50 rounded-lg">
            <div className="flex items-center gap-2 mb-2">
              <Activity className="h-4 w-4 text-pink-600" />
              <span className="text-xs text-gray-600">CPU</span>
            </div>
            <div className="text-2xl font-bold text-pink-600">
              {metrics.cpu_usage_percent.toFixed(0)}%
            </div>
            <div className="text-xs text-gray-500 mt-1">
              Usage
            </div>
          </div>
        )}
      </div>

      {hasMounted && (
        <div className="mt-3 text-xs text-gray-500 text-center">
          Last updated: {new Date(metrics.timestamp).toLocaleTimeString()}
        </div>
      )}
    </Card>
  );
}
