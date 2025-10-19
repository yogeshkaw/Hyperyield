'use client';

import { useState } from 'react';
import { PriceChart } from '@/components/xexchange/PriceChart';
import { TradingInterface } from '@/components/xexchange/TradingInterface';
import { PortfolioDashboard } from '@/components/xexchange/PortfolioDashboard';
import { MarketOverview } from '@/components/xexchange/MarketOverview';
import { ArbitrageOpportunities } from '@/components/xexchange/ArbitrageOpportunities';
import { PairSelector } from '@/components/xexchange/PairSelector';
import { WalletConnect } from '@/components/wallet/WalletConnect';
import { TradeConfirmation } from '@/components/trading/TradeConfirmation';
import { PerformanceMonitor } from '@/components/monitoring/PerformanceMonitor';
import { TransactionHistory } from '@/components/trading/TransactionHistory';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { PairData } from '@/lib/xexchange-client';

export default function TradingPage() {
  const [selectedPair, setSelectedPair] = useState<PairData | null>(null);
  const [selectedToken, setSelectedToken] = useState<string>('EGLD-000000');
  const [walletAddress, setWalletAddress] = useState<string>('');
  const [showTradeConfirmation, setShowTradeConfirmation] = useState(false);
  const [pendingTrade, setPendingTrade] = useState<{
    fromToken: string;
    toToken: string;
    amount: number;
    toAmount: number;
    exchangeRate: number;
    priceImpact: number;
    slippage: number;
  } | null>(null);
  const [tokenIn, setTokenIn] = useState<string>('EGLD-000000');
  const [tokenOut, setTokenOut] = useState<string>('USDC-c76f1f');
  const [amountIn, setAmountIn] = useState<number>(10);

  const handleSelectPair = (pair: PairData) => {
    setSelectedPair(pair);
    setSelectedToken(pair.firstTokenID);
  };

  const handleWalletConnect = (address: string) => {
    setWalletAddress(address);
    console.log('Wallet connected:', address);
  };

  const handleWalletDisconnect = () => {
    setWalletAddress('');
    console.log('Wallet disconnected');
  };

  const handleTrade = (fromToken: string, toToken: string, amount: number) => {
    if (!walletAddress) {
      alert('Please connect your wallet first');
      return;
    }

    // Calculate trade details
    const toAmount = amount * 9045.226; // Mock exchange rate
    const exchangeRate = 9045.226;
    const priceImpact = 0.5;
    const slippage = 0.5;

    setPendingTrade({
      fromToken,
      toToken,
      amount,
      toAmount,
      exchangeRate,
      priceImpact,
      slippage,
    });
    setShowTradeConfirmation(true);
  };

  const handleConfirmTrade = async () => {
    if (!pendingTrade) return;

    // Simulate trade execution
    await new Promise(resolve => setTimeout(resolve, 2000));

    console.log('Trade executed:', pendingTrade);
  };

  const handleCloseTradeConfirmation = () => {
    setShowTradeConfirmation(false);
    setPendingTrade(null);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">xExchange Trading</h2>
          <p className="mt-1 text-sm text-gray-600">
            Trade tokens, monitor markets, and find arbitrage opportunities
          </p>
        </div>

        <div className="flex gap-2">
          <WalletConnect
            onConnect={handleWalletConnect}
            onDisconnect={handleWalletDisconnect}
          />
          <Button variant="success">
            Start AI Agent
          </Button>
        </div>
      </div>

      {/* Main Trading Interface */}
      <Tabs defaultValue="trade" className="space-y-6">
        <TabsList className="grid w-full grid-cols-5">
          <TabsTrigger value="trade">Trade</TabsTrigger>
          <TabsTrigger value="portfolio">Portfolio</TabsTrigger>
          <TabsTrigger value="markets">Markets</TabsTrigger>
          <TabsTrigger value="arbitrage">Arbitrage</TabsTrigger>
          <TabsTrigger value="pairs">Pairs</TabsTrigger>
        </TabsList>

        {/* Multi-DEX Tab removed - only xExchange has real data */}

        {/* Trade Tab */}
        <TabsContent value="trade" className="space-y-6">
          <div className="grid gap-6 lg:grid-cols-3">
            <div className="lg:col-span-2 space-y-6">
              {/* Price Chart */}
              <PriceChart
                tokenId={selectedToken}
                tokenSymbol={selectedToken.split('-')[0]}
              />

              {/* Market Overview Stats */}
              <MarketOverview />

              {/* Arbitrage Opportunities */}
              <ArbitrageOpportunities />
            </div>

            {/* Right Sidebar */}
            <div className="space-y-6">
              {/* Trading Interface */}
              <TradingInterface onTrade={handleTrade} />

              {/* Performance Monitor */}
              <PerformanceMonitor />
            </div>
          </div>
        </TabsContent>

        {/* Portfolio Tab */}
        <TabsContent value="portfolio">
          <div className="grid gap-6 lg:grid-cols-3">
            <div className="lg:col-span-2">
              <PortfolioDashboard />
            </div>
            <div className="space-y-6">
              <TransactionHistory />
              <PerformanceMonitor />
            </div>
          </div>
        </TabsContent>

        {/* Markets Tab */}
        <TabsContent value="markets">
          <MarketOverview />

          <div className="mt-6">
            <PriceChart
              tokenId={selectedToken}
              tokenSymbol={selectedToken.split('-')[0]}
            />
          </div>
        </TabsContent>

        {/* Arbitrage Tab */}
        <TabsContent value="arbitrage">
          <div className="grid gap-6">
            <ArbitrageOpportunities />

            <div className="grid gap-6 lg:grid-cols-2">
              <PriceChart
                tokenId="EGLD-000000"
                tokenSymbol="EGLD"
              />
              <PriceChart
                tokenId="MEX-455c57"
                tokenSymbol="MEX"
              />
            </div>
          </div>
        </TabsContent>

        {/* Pairs Tab */}
        <TabsContent value="pairs">
          <PairSelector onSelectPair={handleSelectPair} />

          {selectedPair && (
            <div className="mt-6 grid gap-6 lg:grid-cols-2">
              <PriceChart
                tokenId={selectedPair.firstTokenID}
                tokenSymbol={selectedPair.firstTokenID.split('-')[0]}
              />
              <PriceChart
                tokenId={selectedPair.secondTokenID}
                tokenSymbol={selectedPair.secondTokenID.split('-')[0]}
              />
            </div>
          )}
        </TabsContent>
      </Tabs>

      {/* Trade Confirmation Modal */}
      {pendingTrade && (
        <TradeConfirmation
          isOpen={showTradeConfirmation}
          onClose={handleCloseTradeConfirmation}
          onConfirm={handleConfirmTrade}
          fromToken={pendingTrade.fromToken}
          toToken={pendingTrade.toToken}
          fromAmount={pendingTrade.amount}
          toAmount={pendingTrade.toAmount}
          exchangeRate={pendingTrade.exchangeRate}
          priceImpact={pendingTrade.priceImpact}
          slippage={pendingTrade.slippage}
          minimumReceived={(pendingTrade.toAmount * (1 - pendingTrade.slippage / 100)).toFixed(6)}
          gasFee="0.001"
        />
      )}
    </div>
  );
}
