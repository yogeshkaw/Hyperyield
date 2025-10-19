'use client';

import { useState, useEffect } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { ArrowRight, ExternalLink, CheckCircle2, XCircle, Clock, RefreshCw } from 'lucide-react';

interface Transaction {
  tx_hash: string;
  wallet_address: string;
  tx_type: 'swap' | 'add_liquidity' | 'remove_liquidity';
  from_token: string;
  to_token: string;
  from_amount: number;
  to_amount: number;
  status: 'pending' | 'success' | 'failed';
  timestamp: string;
  explorer_url: string;
}

interface TransactionHistoryProps {
  walletAddress?: string;
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export function TransactionHistory({ walletAddress }: TransactionHistoryProps) {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchTransactions = async () => {
    if (!walletAddress) {
      setIsLoading(false);
      return;
    }

    try {
      setIsLoading(true);
      const response = await fetch(`${API_BASE}/api/demo/transactions/history/${walletAddress}`);

      if (!response.ok) {
        throw new Error('Failed to fetch transaction history');
      }

      const data = await response.json();
      setTransactions(data.transactions || []);
      setError(null);
    } catch (err) {
      console.error('Failed to fetch transactions:', err);
      setError(err instanceof Error ? err.message : 'Failed to load transactions');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchTransactions();

    // Refresh every 10 seconds to catch status updates
    const interval = setInterval(fetchTransactions, 10000);
    return () => clearInterval(interval);
  }, [walletAddress]);

  const getStatusIcon = (status: Transaction['status']) => {
    switch (status) {
      case 'success':
        return <CheckCircle2 className="h-4 w-4 text-green-600" />;
      case 'failed':
        return <XCircle className="h-4 w-4 text-red-600" />;
      case 'pending':
        return <Clock className="h-4 w-4 text-yellow-600 animate-pulse" />;
    }
  };

  const getStatusColor = (status: Transaction['status']) => {
    switch (status) {
      case 'success':
        return 'text-green-600 bg-green-50';
      case 'failed':
        return 'text-red-600 bg-red-50';
      case 'pending':
        return 'text-yellow-600 bg-yellow-50';
    }
  };

  const formatTime = (timestamp: string) => {
    const diff = Date.now() - new Date(timestamp).getTime();
    const minutes = Math.floor(diff / 60000);
    const hours = Math.floor(minutes / 60);

    if (hours > 0) return `${hours}h ago`;
    if (minutes > 0) return `${minutes}m ago`;
    return 'Just now';
  };

  if (isLoading) {
    return (
      <Card className="p-6">
        <h3 className="font-semibold text-gray-900 mb-4">Transaction History</h3>
        <div className="space-y-3">
          {[1, 2, 3].map(i => (
            <div key={i} className="h-16 bg-gray-100 rounded-lg animate-pulse" />
          ))}
        </div>
      </Card>
    );
  }

  if (error) {
    return (
      <Card className="p-6">
        <h3 className="font-semibold text-gray-900 mb-4">Transaction History</h3>
        <div className="text-center py-8">
          <p className="text-red-600 text-sm mb-2">{error}</p>
          <p className="text-xs text-gray-500 mb-4">Make sure backend is running on {API_BASE}</p>
          <Button onClick={fetchTransactions} variant="outline" size="sm">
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
        <h3 className="font-semibold text-gray-900 mb-4">Transaction History</h3>
        <div className="text-center py-8 text-gray-500">
          <p className="text-sm">Connect your wallet to view transaction history</p>
        </div>
      </Card>
    );
  }

  if (transactions.length === 0) {
    return (
      <Card className="p-6">
        <h3 className="font-semibold text-gray-900 mb-4">Transaction History</h3>
        <div className="text-center py-8 text-gray-500">
          <p className="text-sm">No transactions yet</p>
          <p className="text-xs mt-1">Your trade history will appear here</p>
        </div>
      </Card>
    );
  }

  return (
    <Card className="p-6">
      {/* Live Data Indicator */}
      <div className="bg-gradient-to-r from-green-50 to-blue-50 border border-green-200 rounded-lg p-3 mb-4">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
          <span className="text-xs font-semibold text-gray-900">Real Transaction History from Demo API</span>
          <span className="text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded-full font-medium ml-auto">
            LIVE DATA
          </span>
        </div>
      </div>

      <div className="flex items-center justify-between mb-4">
        <h3 className="font-semibold text-gray-900">Transaction History</h3>
        <Button variant="ghost" size="sm" onClick={fetchTransactions}>
          <RefreshCw className="h-4 w-4 mr-2" />
          Refresh
        </Button>
      </div>

      <div className="space-y-3">
        {transactions.map(tx => (
          <div
            key={tx.tx_hash}
            className="p-3 border rounded-lg hover:border-indigo-300 transition-colors"
          >
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center gap-2">
                {getStatusIcon(tx.status)}
                <span className="text-xs font-medium capitalize">{tx.tx_type.replace('_', ' ')}</span>
              </div>
              <div className="flex items-center gap-2">
                <span className={`text-xs px-2 py-0.5 rounded-full capitalize ${getStatusColor(tx.status)}`}>
                  {tx.status}
                </span>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => window.open(tx.explorer_url, '_blank')}
                  className="h-6 w-6 p-0"
                >
                  <ExternalLink className="h-3 w-3" />
                </Button>
              </div>
            </div>

            <div className="flex items-center gap-2 text-sm">
              <span className="font-medium text-gray-900">
                {tx.from_amount} {tx.from_token.split('-')[0]}
              </span>
              <ArrowRight className="h-3 w-3 text-gray-400" />
              <span className="font-medium text-gray-900">
                {tx.to_amount.toFixed(6)} {tx.to_token.split('-')[0]}
              </span>
            </div>

            <div className="text-xs text-gray-500 mt-1">
              {formatTime(tx.timestamp)}
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
}
