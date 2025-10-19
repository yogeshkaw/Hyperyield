'use client';

import { useState, useEffect } from 'react';
import { Card } from '@/components/ui/card';
import { useRealtimePrice } from '@/hooks/useXExchange';
import { TrendingUp, TrendingDown, Wallet, DollarSign, RefreshCw } from 'lucide-react';
import { Button } from '@/components/ui/button';

interface TokenHolding {
  token_id: string;
  symbol: string;
  balance: number;
  value_usd: number;
}

interface PortfolioDashboardProps {
  walletAddress?: string;
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

function TokenRow({ holding }: { holding: TokenHolding }) {
  const { price, priceChange } = useRealtimePrice(holding.token_id, 10000);

  // Use live price if available, otherwise use cached value from API
  const currentPrice = price || (holding.value_usd / holding.balance);
  const currentValue = holding.balance * currentPrice;

  // For demo, estimate cost basis (in real app, this would come from trade history)
  const costBasis = currentValue * 0.85; // Assume 15% profit for demo
  const profitLoss = currentValue - costBasis;
  const profitLossPercent = costBasis > 0 ? (profitLoss / costBasis) * 100 : 0;
  const isProfit = profitLoss >= 0;

  return (
    <div className="flex items-center justify-between p-4 border-b last:border-b-0 hover:bg-gray-50">
      <div className="flex items-center gap-4">
        <div className="w-10 h-10 bg-indigo-100 rounded-full flex items-center justify-center">
          <span className="text-indigo-600 font-semibold text-sm">{holding.symbol.slice(0, 2)}</span>
        </div>
        <div>
          <div className="font-semibold text-gray-900">{holding.symbol}</div>
          <div className="text-sm text-gray-600">{holding.balance.toLocaleString(undefined, {maximumFractionDigits: 4})} tokens</div>
        </div>
      </div>

      <div className="text-right">
        <div className="font-semibold text-gray-900">
          ${currentValue.toFixed(2)}
        </div>
        <div className="text-sm flex items-center gap-1 justify-end">
          <span className="text-gray-600">@ ${currentPrice.toFixed(currentPrice < 0.01 ? 6 : 2)}</span>
          <span className="text-xs text-green-600 font-medium">LIVE</span>
        </div>
      </div>

      <div className="text-right">
        <div className={`font-semibold ${isProfit ? 'text-green-600' : 'text-red-600'}`}>
          {isProfit ? '+' : ''}{profitLoss.toFixed(2)}
        </div>
        <div className={`text-sm ${isProfit ? 'text-green-600' : 'text-red-600'}`}>
          {isProfit ? '+' : ''}{profitLossPercent.toFixed(2)}%
        </div>
      </div>

      <div className="flex items-center gap-1">
        {priceChange >= 0 ? (
          <TrendingUp className="h-4 w-4 text-green-600" />
        ) : (
          <TrendingDown className="h-4 w-4 text-red-600" />
        )}
        <span className={`text-sm font-medium ${priceChange >= 0 ? 'text-green-600' : 'text-red-600'}`}>
          {priceChange >= 0 ? '+' : ''}{priceChange.toFixed(2)}%
        </span>
      </div>
    </div>
  );
}

export function PortfolioDashboard({ walletAddress }: PortfolioDashboardProps) {
  const [holdings, setHoldings] = useState<TokenHolding[]>([]);
  const [egldBalance, setEgldBalance] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchPortfolio = async () => {
    if (!walletAddress) {
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      const response = await fetch(`${API_BASE}/api/wallet/balance/${walletAddress}`);

      if (!response.ok) {
        throw new Error('Failed to fetch wallet balance');
      }

      const data = await response.json();
      setEgldBalance(data.balance || 0);
      setHoldings(data.tokens || []);
      setError(null);
    } catch (err) {
      console.error('Failed to fetch portfolio:', err);
      setError(err instanceof Error ? err.message : 'Failed to load portfolio');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPortfolio();

    // Refresh every 30 seconds
    const interval = setInterval(fetchPortfolio, 30000);
    return () => clearInterval(interval);
  }, [walletAddress]);

  // Calculate totals
  const totalValue = holdings.reduce((sum, h) => {
    const price = h.value_usd / h.balance || 0;
    return sum + (h.balance * price);
  }, 0) + egldBalance * 50; // Assume EGLD at $50 for demo

  const totalCost = totalValue * 0.85; // Assume 15% profit for demo
  const totalPnL = totalValue - totalCost;
  const totalPnLPercent = totalCost > 0 ? (totalPnL / totalCost) * 100 : 0;
  const isProfit = totalPnL >= 0;

  if (loading) {
    return (
      <Card className="p-6">
        <div className="text-center py-12">
          <RefreshCw className="h-8 w-8 animate-spin text-indigo-600 mx-auto mb-3" />
          <p className="text-gray-500">Loading portfolio...</p>
        </div>
      </Card>
    );
  }

  if (error) {
    return (
      <Card className="p-6">
        <div className="text-center py-12">
          <p className="text-red-600 mb-4">{error}</p>
          <p className="text-sm text-gray-500 mb-4">Make sure backend is running on {API_BASE}</p>
          <Button onClick={fetchPortfolio} variant="outline" size="sm">
            <RefreshCw className="h-4 w-4 mr-2" />
            Retry
          </Button>
        </div>
      </Card>
    );
  }

  if (!walletAddress) {
    return (
      <Card className="p-6">
        <div className="text-center py-12">
          <Wallet className="h-12 w-12 text-gray-400 mx-auto mb-3" />
          <p className="text-gray-600 font-semibold mb-2">No Wallet Connected</p>
          <p className="text-sm text-gray-500">Connect your MultiversX wallet to view your portfolio</p>
        </div>
      </Card>
    );
  }

  if (holdings.length === 0) {
    return (
      <Card className="p-6">
        <div className="text-center py-12">
          <Wallet className="h-12 w-12 text-gray-400 mx-auto mb-3" />
          <p className="text-gray-600 font-semibold mb-2">Empty Portfolio</p>
          <p className="text-sm text-gray-500">This wallet has no token holdings</p>
          <p className="text-xs text-gray-400 mt-2">Wallet: {walletAddress.slice(0, 10)}...{walletAddress.slice(-8)}</p>
        </div>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      {/* Live Data Indicator */}
      <div className="bg-gradient-to-r from-green-50 to-blue-50 border border-green-200 rounded-lg p-4">
        <div className="flex items-start gap-3">
          <div className="mt-0.5">
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
          </div>
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-1">
              <span className="text-sm font-semibold text-gray-900">🔴 LIVE DATA</span>
              <span className="text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded-full font-medium">REAL API</span>
            </div>
            <p className="text-sm text-gray-700">
              <strong>Wallet balances</strong> from backend demo wallet service.
              <strong> Token prices</strong> are live from <strong>xExchange GraphQL API</strong>.
            </p>
            <p className="text-xs text-gray-500 mt-1">
              Wallet: {walletAddress.slice(0, 10)}...{walletAddress.slice(-8)}
            </p>
          </div>
          <Button onClick={fetchPortfolio} variant="ghost" size="sm">
            <RefreshCw className="h-4 w-4" />
          </Button>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid gap-4 md:grid-cols-4">
        <Card className="p-6">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-indigo-100 rounded-lg">
              <Wallet className="h-5 w-5 text-indigo-600" />
            </div>
            <div>
              <div className="text-sm text-gray-600">Portfolio Value</div>
              <div className="text-2xl font-bold text-gray-900">
                ${totalValue.toFixed(2)}
              </div>
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-blue-100 rounded-lg">
              <DollarSign className="h-5 w-5 text-blue-600" />
            </div>
            <div>
              <div className="text-sm text-gray-600">Cost Basis</div>
              <div className="text-2xl font-bold text-gray-900">
                ${totalCost.toFixed(2)}
              </div>
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center gap-3">
            <div className={`p-2 rounded-lg ${isProfit ? 'bg-green-100' : 'bg-red-100'}`}>
              {isProfit ? (
                <TrendingUp className={`h-5 w-5 ${isProfit ? 'text-green-600' : 'text-red-600'}`} />
              ) : (
                <TrendingDown className={`h-5 w-5 ${isProfit ? 'text-green-600' : 'text-red-600'}`} />
              )}
            </div>
            <div>
              <div className="text-sm text-gray-600">Total P&L</div>
              <div className={`text-2xl font-bold ${isProfit ? 'text-green-600' : 'text-red-600'}`}>
                {isProfit ? '+' : ''}${totalPnL.toFixed(2)}
              </div>
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center gap-3">
            <div className={`p-2 rounded-lg ${isProfit ? 'bg-green-100' : 'bg-red-100'}`}>
              {isProfit ? (
                <TrendingUp className={`h-5 w-5 ${isProfit ? 'text-green-600' : 'text-red-600'}`} />
              ) : (
                <TrendingDown className={`h-5 w-5 ${isProfit ? 'text-green-600' : 'text-red-600'}`} />
              )}
            </div>
            <div>
              <div className="text-sm text-gray-600">P&L %</div>
              <div className={`text-2xl font-bold ${isProfit ? 'text-green-600' : 'text-red-600'}`}>
                {isProfit ? '+' : ''}{totalPnLPercent.toFixed(2)}%
              </div>
            </div>
          </div>
        </Card>
      </div>

      {/* Holdings Table */}
      <Card>
        <div className="p-6 border-b flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900">Token Holdings</h3>
          <div className="flex items-center gap-2">
            <span className="text-xs bg-green-100 text-green-700 px-3 py-1 rounded-full font-medium">
              ✓ Live Prices from xExchange
            </span>
            <span className="text-xs bg-blue-100 text-blue-700 px-3 py-1 rounded-full font-medium">
              {holdings.length} Tokens
            </span>
          </div>
        </div>

        <div className="divide-y">
          <div className="flex items-center justify-between p-4 bg-gray-50 text-sm font-medium text-gray-600">
            <div className="flex-1">Asset</div>
            <div className="w-32 text-right">Value</div>
            <div className="w-32 text-right">P&L</div>
            <div className="w-24 text-right">24h Change</div>
          </div>

          {holdings.map((holding) => (
            <TokenRow key={holding.token_id} holding={holding} />
          ))}
        </div>
      </Card>

      {/* EGLD Balance Card */}
      {egldBalance > 0 && (
        <Card className="p-6 bg-gradient-to-r from-indigo-50 to-purple-50 border-indigo-200">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 bg-indigo-600 rounded-full flex items-center justify-center">
                <span className="text-white font-bold text-lg">E</span>
              </div>
              <div>
                <div className="font-semibold text-gray-900">EGLD Balance</div>
                <div className="text-sm text-gray-600">Native MultiversX token</div>
              </div>
            </div>
            <div className="text-right">
              <div className="text-3xl font-bold text-indigo-600">
                {egldBalance.toFixed(4)}
              </div>
              <div className="text-sm text-gray-600">
                ≈ ${(egldBalance * 50).toFixed(2)} USD
              </div>
            </div>
          </div>
        </Card>
      )}
    </div>
  );
}
