"use client";

import { AIBotDashboard } from '@/components/ai-bot/AIBotDashboard';
import { WalletConnect } from '@/components/wallet/WalletConnect';
import { useState } from 'react';

export default function AIBotPage() {
  const [walletAddress, setWalletAddress] = useState<string>('');

  return (
    <div className="container mx-auto p-6 space-y-6">
      <div className="space-y-2">
        <h1 className="text-3xl font-bold">AI Trading Bot</h1>
        <p className="text-muted-foreground">
          Set your risk level, let AI handle everything else
        </p>
      </div>

      {/* Wallet Connection */}
      {!walletAddress ? (
        <div className="flex flex-col items-center justify-center min-h-[400px] space-y-4">
          <p className="text-lg text-muted-foreground">
            Connect your wallet to start AI trading
          </p>
          <WalletConnect onConnect={(address) => setWalletAddress(address)} />
        </div>
      ) : (
        <>
          <div className="flex items-center justify-between p-4 bg-muted rounded-lg">
            <div>
              <p className="text-sm text-muted-foreground">Connected Wallet</p>
              <p className="font-mono">{walletAddress}</p>
            </div>
            <button
              onClick={() => setWalletAddress('')}
              className="text-sm text-red-500 hover:underline"
            >
              Disconnect
            </button>
          </div>

          <AIBotDashboard walletAddress={walletAddress} />
        </>
      )}
    </div>
  );
}
