'use client';

import { useState, useMemo } from 'react';
import { Card } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { useAllPairs } from '@/hooks/useXExchange';
import { Search, TrendingUp, Droplet } from 'lucide-react';
import { PairData } from '@/lib/xexchange-client';

interface PairSelectorProps {
  onSelectPair?: (pair: PairData) => void;
}

export function PairSelector({ onSelectPair }: PairSelectorProps) {
  const [searchQuery, setSearchQuery] = useState('');
  const [sortBy, setSortBy] = useState<'tvl' | 'volume'>('tvl');
  const { pairs, loading, error } = useAllPairs(100);

  const filteredPairs = useMemo(() => {
    let filtered = pairs;

    // Filter by search query
    if (searchQuery) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter(pair =>
        pair.firstTokenID.toLowerCase().includes(query) ||
        pair.secondTokenID.toLowerCase().includes(query) ||
        pair.address.toLowerCase().includes(query)
      );
    }

    // Sort pairs
    filtered.sort((a, b) => {
      if (sortBy === 'tvl') {
        return parseFloat(b.totalValueLockedUSD) - parseFloat(a.totalValueLockedUSD);
      } else {
        return parseFloat(b.volumeUSD24h) - parseFloat(a.volumeUSD24h);
      }
    });

    return filtered;
  }, [pairs, searchQuery, sortBy]);

  return (
    <Card>
      <div className="p-6 border-b">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Select Trading Pair</h3>

        <div className="flex gap-3">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <Input
              placeholder="Search pairs or addresses..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10"
            />
          </div>

          <div className="flex gap-2">
            <button
              onClick={() => setSortBy('tvl')}
              className={`px-4 py-2 text-sm font-medium rounded-lg transition-colors ${
                sortBy === 'tvl'
                  ? 'bg-indigo-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              <Droplet className="h-4 w-4 inline mr-1" />
              TVL
            </button>
            <button
              onClick={() => setSortBy('volume')}
              className={`px-4 py-2 text-sm font-medium rounded-lg transition-colors ${
                sortBy === 'volume'
                  ? 'bg-indigo-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              <TrendingUp className="h-4 w-4 inline mr-1" />
              Volume
            </button>
          </div>
        </div>
      </div>

      <div className="divide-y max-h-[600px] overflow-y-auto">
        {loading ? (
          <div className="p-8 text-center text-gray-500">Loading pairs...</div>
        ) : error ? (
          <div className="p-8 text-center text-red-600">{error}</div>
        ) : filteredPairs.length === 0 ? (
          <div className="p-8 text-center text-gray-500">No pairs found</div>
        ) : (
          filteredPairs.map((pair) => (
            <div
              key={pair.address}
              onClick={() => onSelectPair?.(pair)}
              className="p-4 hover:bg-gray-50 cursor-pointer transition-colors"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className="flex items-center gap-2">
                    <div className="w-8 h-8 bg-indigo-100 rounded-full flex items-center justify-center">
                      <span className="text-indigo-600 font-semibold text-xs">
                        {pair.firstTokenID.split('-')[0].slice(0, 2)}
                      </span>
                    </div>
                    <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center -ml-2">
                      <span className="text-blue-600 font-semibold text-xs">
                        {pair.secondTokenID.split('-')[0].slice(0, 2)}
                      </span>
                    </div>
                  </div>

                  <div>
                    <div className="font-semibold text-gray-900">
                      {pair.firstTokenID.split('-')[0]} / {pair.secondTokenID.split('-')[0]}
                    </div>
                    <div className="text-xs text-gray-600">
                      {pair.address.slice(0, 10)}...{pair.address.slice(-8)}
                    </div>
                  </div>
                </div>

                <div className="flex gap-8">
                  <div className="text-right">
                    <div className="text-xs text-gray-600">TVL</div>
                    <div className="font-semibold text-gray-900">
                      ${parseFloat(pair.totalValueLockedUSD).toLocaleString(undefined, {
                        maximumFractionDigits: 0
                      })}
                    </div>
                  </div>

                  <div className="text-right">
                    <div className="text-xs text-gray-600">24h Volume</div>
                    <div className="font-semibold text-gray-900">
                      ${parseFloat(pair.volumeUSD24h).toLocaleString(undefined, {
                        maximumFractionDigits: 0
                      })}
                    </div>
                  </div>

                  <div className="text-right">
                    <div className="text-xs text-gray-600">Price</div>
                    <div className="font-semibold text-gray-900">
                      ${parseFloat(pair.firstTokenPriceUSD || '0').toFixed(4)}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </Card>
  );
}
