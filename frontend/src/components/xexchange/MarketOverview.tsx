'use client';

import { Card } from '@/components/ui/card';
import { useMarketOverview, useAllPairs } from '@/hooks/useXExchange';
import { TrendingUp, DollarSign, Activity, Layers } from 'lucide-react';
import { PairData } from '@/lib/xexchange-client';

export function MarketOverview() {
  const { overview, loading: overviewLoading } = useMarketOverview(60000); // Refresh every minute
  const { pairs, loading: pairsLoading } = useAllPairs(10);

  if (overviewLoading && !overview) {
    return (
      <div className="grid gap-4 md:grid-cols-4">
        {[1, 2, 3, 4].map(i => (
          <Card key={i} className="p-6 animate-pulse">
            <div className="h-20 bg-gray-200 rounded"></div>
          </Card>
        ))}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Live Data Banner */}
      <div className="bg-gradient-to-r from-green-50 to-emerald-50 border border-green-200 rounded-lg p-3">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
          <span className="text-sm font-semibold text-gray-900">Live Market Data from xExchange</span>
          <span className="text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded-full font-medium ml-auto">REAL-TIME</span>
        </div>
      </div>

      {/* Market Stats */}
      <div className="grid gap-4 md:grid-cols-4">
        <Card className="p-6 overflow-hidden">
          <div className="flex flex-col gap-2">
            <div className="flex items-center gap-2">
              <div className="p-2 bg-green-100 rounded-lg flex-shrink-0">
                <DollarSign className="h-5 w-5 text-green-600" />
              </div>
              <div className="text-sm text-gray-600">Total TVL</div>
            </div>
            <div className="text-lg font-bold text-gray-900">
              ${(overview?.total_tvl_usd || 0) >= 1000000
                ? `${((overview?.total_tvl_usd || 0) / 1000000).toFixed(2)}M`
                : (overview?.total_tvl_usd || 0).toLocaleString(undefined, { maximumFractionDigits: 0 })}
            </div>
          </div>
        </Card>

        <Card className="p-6 overflow-hidden">
          <div className="flex flex-col gap-2">
            <div className="flex items-center gap-2">
              <div className="p-2 bg-blue-100 rounded-lg flex-shrink-0">
                <Activity className="h-5 w-5 text-blue-600" />
              </div>
              <div className="text-sm text-gray-600">24h Volume</div>
            </div>
            <div className="text-lg font-bold text-gray-900">
              ${(overview?.total_volume_24h_usd || 0) >= 1000000
                ? `${((overview?.total_volume_24h_usd || 0) / 1000000).toFixed(2)}M`
                : (overview?.total_volume_24h_usd || 0).toLocaleString(undefined, { maximumFractionDigits: 0 })}
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-purple-100 rounded-lg">
              <Layers className="h-5 w-5 text-purple-600" />
            </div>
            <div>
              <div className="text-sm text-gray-600">Active Pairs</div>
              <div className="text-2xl font-bold text-gray-900">
                {overview?.active_pairs || 0}
              </div>
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-indigo-100 rounded-lg">
              <TrendingUp className="h-5 w-5 text-indigo-600" />
            </div>
            <div>
              <div className="text-sm text-gray-600">Network</div>
              <div className="text-2xl font-bold text-gray-900">
                {overview?.network || 'MultiversX'}
              </div>
            </div>
          </div>
        </Card>
      </div>

      {/* Top Pairs */}
      <Card>
        <div className="p-6 border-b">
          <h3 className="text-lg font-semibold text-gray-900">Top Liquidity Pools</h3>
        </div>

        <div className="divide-y">
          <div className="flex items-center justify-between p-4 bg-gray-50 text-sm font-medium text-gray-600">
            <div className="flex-1">Pair</div>
            <div className="w-32 text-right">TVL</div>
            <div className="w-32 text-right">24h Volume</div>
            <div className="w-24 text-right">Price</div>
          </div>

          {pairsLoading ? (
            <div className="p-8 text-center text-gray-500">Loading pairs...</div>
          ) : pairs.length === 0 ? (
            <div className="p-8 text-center text-gray-500">No pairs available</div>
          ) : (
            pairs.slice(0, 10).map((pair: PairData) => (
              <div key={pair.address} className="flex items-center justify-between p-4 hover:bg-gray-50">
                <div className="flex-1">
                  <div className="font-semibold text-gray-900">
                    {pair.firstTokenID.split('-')[0]} / {pair.secondTokenID.split('-')[0]}
                  </div>
                  <div className="text-sm text-gray-600">
                    {pair.address.slice(0, 8)}...{pair.address.slice(-6)}
                  </div>
                </div>

                <div className="w-32 text-right">
                  <div className="font-semibold text-gray-900 text-sm truncate">
                    ${parseFloat(pair.totalValueLockedUSD).toLocaleString(undefined, { maximumFractionDigits: 0 })}
                  </div>
                </div>

                <div className="w-32 text-right">
                  <div className="font-semibold text-gray-900 text-sm truncate">
                    ${parseFloat(pair.volumeUSD24h).toLocaleString(undefined, { maximumFractionDigits: 0 })}
                  </div>
                </div>

                <div className="w-24 text-right">
                  <div className="font-semibold text-gray-900">
                    ${parseFloat(pair.firstTokenPriceUSD || '0').toFixed(2)}
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      </Card>
    </div>
  );
}
