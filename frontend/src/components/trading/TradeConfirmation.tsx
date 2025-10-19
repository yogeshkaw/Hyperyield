'use client';

import { useState } from 'react';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogFooter } from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { AlertCircle, ArrowRight, CheckCircle2, Loader2, TrendingDown, TrendingUp } from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

interface TradeConfirmationProps {
  isOpen: boolean;
  onClose: () => void;
  onConfirm: () => Promise<void>;
  fromToken: string;
  toToken: string;
  fromAmount: number;
  toAmount: number;
  exchangeRate: number;
  priceImpact: number;
  slippage: number;
  minimumReceived: string;
  gasFee: string;
  walletAddress?: string;
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export function TradeConfirmation({
  isOpen,
  onClose,
  onConfirm,
  fromToken,
  toToken,
  fromAmount,
  toAmount,
  exchangeRate,
  priceImpact,
  slippage,
  minimumReceived,
  gasFee,
  walletAddress,
}: TradeConfirmationProps) {
  const [isProcessing, setIsProcessing] = useState(false);
  const [isSuccess, setIsSuccess] = useState(false);
  const [txHash, setTxHash] = useState<string>('');
  const [explorerUrl, setExplorerUrl] = useState<string>('');
  const { toast } = useToast();

  const handleConfirm = async () => {
    if (!walletAddress) {
      toast({
        title: "No Wallet Connected",
        description: "Please connect your wallet before trading",
        variant: "destructive",
      });
      return;
    }

    setIsProcessing(true);
    try {
      // Call backend API to create transaction
      const response = await fetch(`${API_BASE}/api/demo/transactions/confirm-trade`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          wallet_address: walletAddress,
          from_token: fromToken,
          to_token: toToken,
          from_amount: fromAmount,
          to_amount: toAmount,
          exchange_rate: exchangeRate,
          price_impact: priceImpact,
          slippage: slippage,
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to execute trade');
      }

      const data = await response.json();

      // Call onConfirm callback
      await onConfirm();

      setTxHash(data.tx_hash);
      setExplorerUrl(data.explorer_url);
      setIsSuccess(true);

      toast({
        title: "Trade Executed Successfully",
        description: `Swapped ${fromAmount} ${fromToken.split('-')[0]} for ${toAmount.toFixed(6)} ${toToken.split('-')[0]}`,
      });

      // Close after 5 seconds
      setTimeout(() => {
        handleClose();
      }, 5000);
    } catch (error) {
      console.error('Failed to execute trade:', error);
      toast({
        title: "Trade Failed",
        description: "Failed to execute trade. Make sure backend is running.",
        variant: "destructive",
      });
      setIsProcessing(false);
    }
  };

  const handleClose = () => {
    setIsProcessing(false);
    setIsSuccess(false);
    setTxHash('');
    onClose();
  };

  if (isSuccess) {
    return (
      <Dialog open={isOpen} onOpenChange={handleClose}>
        <DialogContent className="sm:max-w-md">
          <DialogHeader>
            <div className="flex flex-col items-center text-center">
              <div className="h-16 w-16 rounded-full bg-green-100 flex items-center justify-center mb-4">
                <CheckCircle2 className="h-10 w-10 text-green-600" />
              </div>
              <DialogTitle className="text-2xl">Transaction Submitted</DialogTitle>
              <DialogDescription>
                Your trade has been successfully executed on devnet
              </DialogDescription>
            </div>
          </DialogHeader>

          <div className="space-y-4">
            {/* Live Data Indicator */}
            <div className="bg-gradient-to-r from-green-50 to-blue-50 border border-green-200 rounded-lg p-3">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                <span className="text-xs font-semibold text-gray-900">Transaction Created via Demo API</span>
                <span className="text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded-full font-medium ml-auto">
                  DEVNET
                </span>
              </div>
            </div>

            <Card className="p-4 bg-gray-50">
              <div className="text-center">
                <div className="text-sm text-gray-600 mb-1">You swapped</div>
                <div className="text-2xl font-bold text-gray-900 mb-2 break-words">
                  {fromAmount} {fromToken.split('-')[0]}
                </div>
                <ArrowRight className="h-5 w-5 mx-auto text-gray-400 mb-2" />
                <div className="text-sm text-gray-600 mb-1">For approximately</div>
                <div className="text-2xl font-bold text-green-600 break-words">
                  {toAmount.toFixed(6)} {toToken.split('-')[0]}
                </div>
              </div>
            </Card>

            <div className="p-3 bg-blue-50 rounded-lg">
              <div className="text-xs text-gray-600 mb-1">Transaction Hash</div>
              <code className="text-xs break-all text-blue-900 font-mono">
                {txHash}
              </code>
            </div>

            <Button
              onClick={() => window.open(explorerUrl, '_blank')}
              variant="outline"
              className="w-full"
            >
              View on Explorer
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    );
  }

  return (
    <Dialog open={isOpen} onOpenChange={handleClose}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Confirm Trade</DialogTitle>
          <DialogDescription>
            Review your trade details before confirming
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-4">
          {/* Trade Preview */}
          <Card className="p-4 bg-gradient-to-br from-indigo-50 to-purple-50 border-indigo-200">
            <div className="flex items-center justify-between mb-4">
              <div className="text-center flex-1 min-w-0">
                <div className="text-sm text-gray-600 mb-1">You pay</div>
                <div className="text-xl font-bold text-gray-900 break-words">
                  {fromAmount} {fromToken.split('-')[0]}
                </div>
              </div>

              <ArrowRight className="h-5 w-5 text-gray-400 mx-2 flex-shrink-0" />

              <div className="text-center flex-1 min-w-0">
                <div className="text-sm text-gray-600 mb-1">You receive</div>
                <div className="text-xl font-bold text-green-600 break-words">
                  {toAmount.toFixed(6)} {toToken.split('-')[0]}
                </div>
              </div>
            </div>

            <div className="text-xs text-center text-gray-600 break-words px-2">
              Exchange Rate: 1 {fromToken.split('-')[0]} = {exchangeRate.toFixed(6)} {toToken.split('-')[0]}
            </div>
          </Card>

          {/* Trade Details */}
          <div className="space-y-2 text-sm">
            <div className="flex justify-between items-center py-2 border-b">
              <span className="text-gray-600">Price Impact</span>
              <span className={`font-medium flex items-center gap-1 ${
                priceImpact > 1 ? 'text-red-600' : priceImpact > 0.5 ? 'text-orange-600' : 'text-green-600'
              }`}>
                {priceImpact > 1 ? <TrendingDown className="h-4 w-4" /> : <TrendingUp className="h-4 w-4" />}
                {priceImpact.toFixed(2)}%
              </span>
            </div>

            <div className="flex justify-between items-center py-2 border-b">
              <span className="text-gray-600">Slippage Tolerance</span>
              <span className="font-medium">{slippage}%</span>
            </div>

            <div className="flex justify-between items-center py-2 border-b gap-2">
              <span className="text-gray-600 flex-shrink-0">Minimum Received</span>
              <span className="font-medium text-right break-words">{minimumReceived} {toToken.split('-')[0]}</span>
            </div>

            <div className="flex justify-between items-center py-2 border-b">
              <span className="text-gray-600">Network Fee</span>
              <span className="font-medium">{gasFee} EGLD</span>
            </div>
          </div>

          {/* Warning for high price impact */}
          {priceImpact > 1 && (
            <div className="p-3 bg-red-50 rounded-lg flex gap-2 text-sm text-red-900">
              <AlertCircle className="h-4 w-4 mt-0.5 flex-shrink-0" />
              <div>
                <div className="font-semibold mb-1">High Price Impact</div>
                <div className="text-xs">
                  This trade will move the market significantly. Consider breaking it into smaller trades.
                </div>
              </div>
            </div>
          )}

          {/* Info note */}
          <div className="p-3 bg-blue-50 rounded-lg text-xs text-blue-900 flex gap-2">
            <AlertCircle className="h-3 w-3 flex-shrink-0 mt-0.5" />
            <span>Output is estimated. You will receive at least {minimumReceived} {toToken.split('-')[0]} or the transaction will revert.</span>
          </div>
        </div>

        <DialogFooter className="sm:flex-col gap-2">
          <Button
            onClick={handleConfirm}
            disabled={isProcessing}
            className="w-full"
            variant="gradient"
            size="lg"
          >
            {isProcessing ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin mr-2" />
                Processing...
              </>
            ) : (
              'Confirm Trade'
            )}
          </Button>
          <Button
            onClick={handleClose}
            disabled={isProcessing}
            variant="outline"
            className="w-full"
          >
            Cancel
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
