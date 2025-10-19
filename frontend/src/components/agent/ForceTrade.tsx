'use client';

import React, { useState } from 'react';
import { Button } from '@/components/ui/button';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Zap, AlertTriangle, ArrowRight, TrendingUp, Clock, DollarSign } from 'lucide-react';
import { cn } from '@/lib/utils';

interface ForceTradeProps {
  credentialId: string | null;
  onTradeExecuted?: (result: any) => void;
}

interface TradeDetails {
  tokenIn: string;
  tokenOut: string;
  amountIn: string;
  estimatedOut: number;
  priceImpact: number;
  executionTime: number;
  fees: number;
}

const popularPairs = [
  { label: 'EGLD → USDC', tokenIn: 'EGLD', tokenOut: 'USDC', icon: '💎' },
  { label: 'USDC → EGLD', tokenIn: 'USDC', tokenOut: 'EGLD', icon: '💵' },
  { label: 'MEX → USDC', tokenIn: 'MEX', tokenOut: 'USDC', icon: '🔄' },
  { label: 'EGLD → MEX', tokenIn: 'EGLD', tokenOut: 'MEX', icon: '⚡' },
];

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export function ForceTrade({ credentialId, onTradeExecuted }: ForceTradeProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [isExecuting, setIsExecuting] = useState(false);
  const [selectedPair, setSelectedPair] = useState(popularPairs[0]);
  const [amount, setAmount] = useState('');
  const [tradeDetails, setTradeDetails] = useState<TradeDetails | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Simulate trade estimation
  const estimateTrade = async () => {
    if (!amount || parseFloat(amount) <= 0) {
      setTradeDetails(null);
      return;
    }

    // Mock estimation - in production, call actual API
    const estimatedOut = parseFloat(amount) * (selectedPair.tokenIn === 'EGLD' ? 45.2 : 0.022);
    const priceImpact = Math.random() * 2; // 0-2%
    const fees = parseFloat(amount) * 0.003; // 0.3% fee

    setTradeDetails({
      tokenIn: selectedPair.tokenIn,
      tokenOut: selectedPair.tokenOut,
      amountIn: amount,
      estimatedOut,
      priceImpact,
      executionTime: 2.5,
      fees,
    });
  };

  React.useEffect(() => {
    const timer = setTimeout(estimateTrade, 300);
    return () => clearTimeout(timer);
  }, [amount, selectedPair]);

  const handleExecute = async () => {
    if (!credentialId || !tradeDetails) {
      return;
    }

    setIsExecuting(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE}/api/demo/trade/force`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          credential_id: credentialId,
          token_in: tradeDetails.tokenIn,
          token_out: tradeDetails.tokenOut,
          amount_in: parseFloat(tradeDetails.amountIn),
        }),
      });

      if (!response.ok) {
        throw new Error('Trade execution failed');
      }

      const result = await response.json();
      onTradeExecuted?.(result);
      setIsOpen(false);
      setAmount('');
      setTradeDetails(null);
    } catch (err) {
      console.error('Trade execution error:', err);
      setError(err instanceof Error ? err.message : 'Failed to execute trade');
    } finally {
      setIsExecuting(false);
    }
  };

  const isPriceImpactHigh = tradeDetails && tradeDetails.priceImpact > 1;

  return (
    <Dialog open={isOpen} onOpenChange={setIsOpen}>
      <DialogTrigger asChild>
        <Button
          size="lg"
          variant="gradient"
          className="w-full relative overflow-hidden group"
          disabled={!credentialId}
        >
          <div className="absolute inset-0 bg-gradient-to-r from-yellow-400 via-orange-500 to-red-500 opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
          <Zap className="h-5 w-5 mr-2 relative z-10" />
          <span className="relative z-10 font-bold">Force Trade Now</span>
          <div className="absolute top-0 right-0 w-24 h-24 bg-white opacity-20 rounded-full blur-xl group-hover:scale-150 transition-transform duration-500" />
        </Button>
      </DialogTrigger>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2 text-2xl">
            <Zap className="h-6 w-6 text-yellow-500" />
            Force Trade Execution
          </DialogTitle>
          <DialogDescription>
            Manually execute a trade bypassing normal agent decision-making
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-6 py-4">
          {/* Token Pair Selection */}
          <div className="space-y-2">
            <Label>Select Trading Pair</Label>
            <div className="grid grid-cols-2 gap-2">
              {popularPairs.map((pair) => (
                <Button
                  key={pair.label}
                  variant={selectedPair === pair ? 'default' : 'outline'}
                  className="h-auto py-3"
                  onClick={() => setSelectedPair(pair)}
                >
                  <div className="flex flex-col items-center gap-1">
                    <span className="text-xl">{pair.icon}</span>
                    <span className="text-xs font-medium">{pair.label}</span>
                  </div>
                </Button>
              ))}
            </div>
          </div>

          {/* Amount Input */}
          <div className="space-y-2">
            <Label htmlFor="amount">Amount ({selectedPair.tokenIn})</Label>
            <div className="relative">
              <Input
                id="amount"
                type="number"
                placeholder="0.00"
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                className="pr-16 text-lg font-semibold"
                step="0.01"
                min="0"
              />
              <div className="absolute right-3 top-1/2 -translate-y-1/2 text-sm font-medium text-gray-500">
                {selectedPair.tokenIn}
              </div>
            </div>
          </div>

          {/* Trade Estimation */}
          {tradeDetails && (
            <div className="space-y-3 bg-gradient-to-br from-blue-50 to-indigo-50 p-4 rounded-lg border border-blue-200">
              <div className="flex items-center justify-between text-sm">
                <span className="text-gray-700">Estimated Output</span>
                <div className="flex items-center gap-2">
                  <span className="font-bold text-lg text-gray-900">
                    {tradeDetails.estimatedOut.toFixed(4)}
                  </span>
                  <span className="text-gray-600">{tradeDetails.tokenOut}</span>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-2 text-xs">
                <div className="bg-white p-2 rounded">
                  <div className="flex items-center gap-1 text-gray-600 mb-1">
                    <TrendingUp className="h-3 w-3" />
                    <span>Impact</span>
                  </div>
                  <span className={cn(
                    "font-semibold",
                    isPriceImpactHigh ? "text-orange-600" : "text-green-600"
                  )}>
                    {tradeDetails.priceImpact.toFixed(2)}%
                  </span>
                </div>
                <div className="bg-white p-2 rounded">
                  <div className="flex items-center gap-1 text-gray-600 mb-1">
                    <Clock className="h-3 w-3" />
                    <span>Time</span>
                  </div>
                  <span className="font-semibold text-gray-900">
                    ~{tradeDetails.executionTime}s
                  </span>
                </div>
                <div className="bg-white p-2 rounded">
                  <div className="flex items-center gap-1 text-gray-600 mb-1">
                    <DollarSign className="h-3 w-3" />
                    <span>Fees</span>
                  </div>
                  <span className="font-semibold text-gray-900">
                    {tradeDetails.fees.toFixed(4)}
                  </span>
                </div>
              </div>

              {isPriceImpactHigh && (
                <div className="flex items-start gap-2 bg-orange-100 border border-orange-300 p-2 rounded text-xs text-orange-800">
                  <AlertTriangle className="h-4 w-4 flex-shrink-0 mt-0.5" />
                  <span>High price impact detected. Consider reducing trade size.</span>
                </div>
              )}
            </div>
          )}

          {/* Safety Warning */}
          <div className="flex items-start gap-2 bg-amber-50 border border-amber-300 p-3 rounded-lg">
            <AlertTriangle className="h-5 w-5 text-amber-600 flex-shrink-0 mt-0.5" />
            <div className="text-sm text-amber-900">
              <p className="font-semibold mb-1">Manual Override Warning</p>
              <p className="text-xs">
                This will bypass AI agent analysis and risk management. Use only when you're
                certain about the trade execution.
              </p>
            </div>
          </div>

          {error && (
            <div className="text-sm text-red-600 bg-red-50 p-3 rounded">
              {error}
            </div>
          )}
        </div>

        <DialogFooter>
          <Button
            variant="outline"
            onClick={() => setIsOpen(false)}
            disabled={isExecuting}
          >
            Cancel
          </Button>
          <Button
            onClick={handleExecute}
            disabled={!tradeDetails || isExecuting || !credentialId}
            className="bg-gradient-to-r from-orange-600 to-red-600 hover:from-orange-700 hover:to-red-700"
          >
            {isExecuting ? (
              <>
                <div className="h-4 w-4 border-2 border-white border-t-transparent rounded-full animate-spin mr-2" />
                Executing...
              </>
            ) : (
              <>
                <Zap className="h-4 w-4 mr-2" />
                Execute Trade
              </>
            )}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
