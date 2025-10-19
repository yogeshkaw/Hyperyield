'use client';

import { useState, useEffect } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { useTokenPrice, usePairData, useAllPairs } from '@/hooks/useXExchange';
import { ArrowDownUp } from 'lucide-react';

interface TradingInterfaceProps {
  onTrade?: (fromToken: string, toToken: string, amount: number) => void;
}

export function TradingInterface({ onTrade }: TradingInterfaceProps) {
  const [fromToken, setFromToken] = useState<string>('EGLD-000000');
  const [toToken, setToToken] = useState<string>('MEX-455c57');
  const [fromAmount, setFromAmount] = useState<string>('');
  const [toAmount, setToAmount] = useState<string>('');
  const [slippage, setSlippage] = useState<string>('0.5');

  const { pairs, loading: pairsLoading } = useAllPairs(100);
  const { price: fromPrice } = useTokenPrice(fromToken);
  const { price: toPrice } = useTokenPrice(toToken);
  const { pair, loading: pairLoading } = usePairData(fromToken, toToken);

  // Extract unique tokens from pairs
  const availableTokens = Array.from(
    new Set(
      pairs.flatMap(p => [
        { id: p.firstTokenID, symbol: p.firstTokenID.split('-')[0] },
        { id: p.secondTokenID, symbol: p.secondTokenID.split('-')[0] }
      ])
    )
  ).filter((token, index, self) =>
    index === self.findIndex(t => t.id === token.id)
  );

  useEffect(() => {
    // Auto-calculate toAmount when fromAmount or prices change
    if (fromAmount && fromPrice && toPrice) {
      const from = parseFloat(fromAmount);
      if (!isNaN(from)) {
        const estimatedTo = (from * fromPrice) / toPrice;
        setToAmount(estimatedTo.toFixed(6));
      }
    }
  }, [fromAmount, fromPrice, toPrice]);

  const handleSwapTokens = () => {
    const tempToken = fromToken;
    const tempAmount = fromAmount;

    setFromToken(toToken);
    setToToken(tempToken);
    setFromAmount(toAmount);
    setToAmount(tempAmount);
  };

  const handleFromAmountChange = (value: string) => {
    setFromAmount(value);
  };

  const handleTrade = () => {
    const amount = parseFloat(fromAmount);
    if (!isNaN(amount) && amount > 0 && onTrade) {
      onTrade(fromToken, toToken, amount);
    }
  };

  const priceImpact = pair ? 0.5 : 0; // Simplified - would calculate from pair data
  const exchangeRate = fromPrice && toPrice ? toPrice / fromPrice : 0;
  const minimumReceived = toAmount ? (parseFloat(toAmount) * (1 - parseFloat(slippage) / 100)).toFixed(6) : '0';

  return (
    <Card className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold text-gray-900">Swap Tokens</h3>
        <span className="text-xs bg-green-100 text-green-700 px-2 py-1 rounded-full font-medium flex items-center gap-1">
          <div className="w-1.5 h-1.5 bg-green-500 rounded-full animate-pulse"></div>
          Live Rates
        </span>
      </div>

      {/* From Token */}
      <div className="space-y-2 mb-4">
        <Label htmlFor="from-token">From</Label>
        <div className="flex gap-2">
          <div className="flex-1">
            <Select value={fromToken} onValueChange={setFromToken}>
              <SelectTrigger id="from-token">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {availableTokens.map(token => (
                  <SelectItem key={token.id} value={token.id}>
                    {token.symbol}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div className="flex-1">
            <Input
              type="number"
              placeholder="0.0"
              value={fromAmount}
              onChange={(e) => handleFromAmountChange(e.target.value)}
              step="0.000001"
            />
          </div>
        </div>
        {fromPrice && (
          <div className="text-sm text-gray-600 truncate">
            ≈ ${fromAmount ? (parseFloat(fromAmount) * fromPrice).toFixed(2) : '0.00'}
          </div>
        )}
      </div>

      {/* Swap Button */}
      <div className="flex justify-center my-4">
        <Button
          variant="outline"
          size="sm"
          onClick={handleSwapTokens}
          className="rounded-full p-2 hover:rotate-180 transition-transform duration-300"
        >
          <ArrowDownUp className="h-4 w-4" />
        </Button>
      </div>

      {/* To Token */}
      <div className="space-y-2 mb-6">
        <Label htmlFor="to-token">To</Label>
        <div className="flex gap-2">
          <div className="flex-1">
            <Select value={toToken} onValueChange={setToToken}>
              <SelectTrigger id="to-token">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {availableTokens.map(token => (
                  <SelectItem key={token.id} value={token.id}>
                    {token.symbol}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div className="flex-1">
            <Input
              type="number"
              placeholder="0.0"
              value={toAmount}
              readOnly
              className="bg-gray-50"
            />
          </div>
        </div>
        {toPrice && (
          <div className="text-sm text-gray-600 truncate">
            ≈ ${toAmount ? (parseFloat(toAmount) * toPrice).toFixed(2) : '0.00'}
          </div>
        )}
      </div>

      {/* Trade Details */}
      {fromAmount && toAmount && (
        <div className="space-y-3 mb-6 p-4 bg-gray-50 rounded-lg text-sm">
          <div className="flex justify-between items-center gap-3">
            <span className="text-gray-600 text-xs whitespace-nowrap">Exchange Rate</span>
            <span className="font-medium text-xs text-right">
              1 {fromToken.split('-')[0]} = {exchangeRate.toFixed(4)} {toToken.split('-')[0]}
            </span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-gray-600 text-xs">Price Impact</span>
            <span className={`font-medium text-xs ${priceImpact > 1 ? 'text-red-600' : 'text-green-600'}`}>
              ~{priceImpact.toFixed(2)}%
            </span>
          </div>
          <div className="flex flex-col gap-2">
            <span className="text-gray-600 text-xs">Slippage Tolerance</span>
            <div className="flex gap-1 flex-wrap">
              {['0.5', '1.0', '2.0'].map(value => (
                <button
                  key={value}
                  onClick={() => setSlippage(value)}
                  className={`px-2 py-1 text-xs rounded ${
                    slippage === value
                      ? 'bg-indigo-600 text-white'
                      : 'bg-white text-gray-700 border'
                  }`}
                >
                  {value}%
                </button>
              ))}
              <Input
                type="number"
                value={slippage}
                onChange={(e) => setSlippage(e.target.value)}
                className="w-16 h-6 text-xs px-2"
                step="0.1"
              />
            </div>
          </div>
          <div className="flex justify-between items-center gap-3">
            <span className="text-gray-600 text-xs whitespace-nowrap">Minimum Received</span>
            <span className="font-medium text-xs text-right">
              {minimumReceived} {toToken.split('-')[0]}
            </span>
          </div>
        </div>
      )}

      {/* Trade Button */}
      <Button
        onClick={handleTrade}
        disabled={!fromAmount || parseFloat(fromAmount) <= 0 || pairLoading}
        className="w-full"
        variant="gradient"
        size="lg"
      >
        {pairLoading ? 'Loading...' : 'Swap Tokens'}
      </Button>

      {pair && (
        <div className="mt-4 p-3 bg-blue-50 rounded-lg text-xs text-blue-900">
          <div className="font-medium mb-1">Liquidity Pool Info</div>
          <div className="truncate">TVL: ${parseFloat(pair.totalValueLockedUSD).toLocaleString()}</div>
          <div className="truncate">24h Volume: ${parseFloat(pair.volumeUSD24h).toLocaleString()}</div>
        </div>
      )}
    </Card>
  );
}
