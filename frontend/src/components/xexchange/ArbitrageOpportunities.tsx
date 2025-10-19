'use client';

import { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { useArbitrageOpportunities } from '@/hooks/useXExchange';
import { ArrowRight, TrendingUp, Clock } from 'lucide-react';
import { format } from 'date-fns';

const commonTokens = [
  { id: 'EGLD-000000', symbol: 'EGLD' },
  { id: 'MEX-455c57', symbol: 'MEX' },
  { id: 'USDC-c76f1f', symbol: 'USDC' },
  { id: 'WEGLD-bd4d79', symbol: 'WEGLD' },
];

export function ArbitrageOpportunities() {
  const [selectedToken, setSelectedToken] = useState<string>('EGLD-000000');
  const [minProfit, setMinProfit] = useState<number>(1.0);

  const { opportunities, loading, error } = useArbitrageOpportunities(
    selectedToken,
    minProfit,
    30000 // Refresh every 30 seconds
  );

  return (
    <Card>
      <div className="p-6 border-b">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-semibold text-gray-900">Arbitrage Opportunities</h3>
            <p className="text-sm text-gray-600 mt-1">
              Real-time price differences across liquidity pools
            </p>
          </div>

          <div className="flex items-center gap-3">
            <Select value={selectedToken} onValueChange={setSelectedToken}>
              <SelectTrigger className="w-32">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {commonTokens.map(token => (
                  <SelectItem key={token.id} value={token.id}>
                    {token.symbol}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>

            <Select value={minProfit.toString()} onValueChange={(v) => setMinProfit(parseFloat(v))}>
              <SelectTrigger className="w-32">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="0.5">Min 0.5%</SelectItem>
                <SelectItem value="1.0">Min 1.0%</SelectItem>
                <SelectItem value="2.0">Min 2.0%</SelectItem>
                <SelectItem value="5.0">Min 5.0%</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>
      </div>

      <div className="divide-y">
        {loading ? (
          <div className="p-8 text-center text-gray-500">
            Scanning for opportunities...
          </div>
        ) : error ? (
          <div className="p-8 text-center text-red-600">
            {error}
          </div>
        ) : opportunities.length === 0 ? (
          <div className="p-8 text-center text-gray-500">
            No arbitrage opportunities found above {minProfit}% profit
          </div>
        ) : (
          opportunities.map((opp, index) => (
            <div key={index} className="p-4 hover:bg-gray-50 transition-colors">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4 flex-1">
                  <div className="flex items-center gap-2">
                    <div className="px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm font-semibold">
                      +{opp.profit_percent.toFixed(2)}%
                    </div>
                  </div>

                  <div className="flex items-center gap-3">
                    <div className="text-center">
                      <div className="text-xs text-gray-600 mb-1">Buy</div>
                      <div className="px-3 py-1 bg-blue-50 border border-blue-200 rounded text-sm font-medium">
                        {opp.buy_pair.slice(0, 6)}...
                      </div>
                      <div className="text-xs text-gray-900 mt-1 font-semibold">
                        ${opp.buy_price.toFixed(6)}
                      </div>
                    </div>

                    <ArrowRight className="h-5 w-5 text-gray-400" />

                    <div className="text-center">
                      <div className="text-xs text-gray-600 mb-1">Sell</div>
                      <div className="px-3 py-1 bg-green-50 border border-green-200 rounded text-sm font-medium">
                        {opp.sell_pair.slice(0, 6)}...
                      </div>
                      <div className="text-xs text-gray-900 mt-1 font-semibold">
                        ${opp.sell_price.toFixed(6)}
                      </div>
                    </div>
                  </div>

                  <div className="flex flex-col gap-1">
                    <div className="text-xs text-gray-600">
                      Est. Gas: ${opp.estimated_gas_cost.toFixed(4)}
                    </div>
                    <div className="text-xs text-gray-600 flex items-center gap-1">
                      <Clock className="h-3 w-3" />
                      {format(new Date(opp.timestamp), 'HH:mm:ss')}
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  <Button size="sm" variant="outline">
                    View Details
                  </Button>
                  <Button size="sm" className="bg-green-600 hover:bg-green-700">
                    Execute
                  </Button>
                </div>
              </div>

              <div className="mt-3 p-3 bg-yellow-50 border border-yellow-200 rounded-lg text-xs">
                <div className="flex items-center gap-2 text-yellow-800">
                  <TrendingUp className="h-4 w-4" />
                  <span className="font-medium">
                    Net Profit: ${(opp.sell_price - opp.buy_price - opp.estimated_gas_cost).toFixed(6)}
                    ({((opp.profit_percent - (opp.estimated_gas_cost / opp.buy_price * 100))).toFixed(2)}% after gas)
                  </span>
                </div>
              </div>
            </div>
          ))
        )}
      </div>

      {opportunities.length > 0 && (
        <div className="p-4 bg-gray-50 border-t">
          <div className="flex items-center justify-between text-sm">
            <div className="text-gray-600">
              Found {opportunities.length} {opportunities.length === 1 ? 'opportunity' : 'opportunities'}
            </div>
            <div className="text-indigo-600 font-medium">
              Auto-refresh: 30s
            </div>
          </div>
        </div>
      )}
    </Card>
  );
}
