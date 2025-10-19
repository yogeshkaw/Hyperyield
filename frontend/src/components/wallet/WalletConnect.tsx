'use client';

import { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Wallet, Check, Copy, ExternalLink, LogOut, AlertCircle } from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

interface WalletConnectProps {
  onConnect?: (address: string) => void;
  onDisconnect?: () => void;
}

export function WalletConnect({ onConnect, onDisconnect }: WalletConnectProps) {
  const [isConnected, setIsConnected] = useState(false);
  const [address, setAddress] = useState<string>('');
  const [balance, setBalance] = useState<string>('0');
  const [isLoading, setIsLoading] = useState(false);
  const [showDialog, setShowDialog] = useState(false);
  const [copied, setCopied] = useState(false);
  const { toast } = useToast();

  useEffect(() => {
    // Check if wallet is already connected from localStorage
    const savedAddress = localStorage.getItem('wallet_address');
    if (savedAddress) {
      setAddress(savedAddress);
      setIsConnected(true);
      fetchBalance(savedAddress);
    }
  }, []);

  const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

  const fetchBalance = async (addr: string) => {
    try {
      const response = await fetch(`${API_BASE}/api/wallet/balance/${addr}`);

      if (!response.ok) {
        throw new Error('Failed to fetch balance');
      }

      const data = await response.json();
      setBalance(data.balance.toFixed(4));
    } catch (error) {
      console.error('Failed to fetch balance:', error);
      setBalance('0.0000');
    }
  };

  const handleConnect = async (method: 'extension' | 'walletconnect' | 'ledger' | 'web') => {
    setIsLoading(true);
    try {
      // Call backend API to connect wallet (creates demo devnet wallet)
      const response = await fetch(`${API_BASE}/api/wallet/connect`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ method }),
      });

      if (!response.ok) {
        throw new Error('Failed to connect wallet');
      }

      const data = await response.json();

      setAddress(data.address);
      setBalance(data.balance.toFixed(4));
      setIsConnected(true);
      localStorage.setItem('wallet_address', data.address);
      setShowDialog(false);

      if (onConnect) onConnect(data.address);

      toast({
        title: "Wallet Connected",
        description: `Successfully connected demo ${data.network} wallet via ${method}`,
      });
    } catch (error) {
      console.error('Failed to connect wallet:', error);
      toast({
        title: "Connection Failed",
        description: "Failed to connect wallet. Make sure backend is running.",
        variant: "destructive",
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleDisconnect = async () => {
    try {
      // Call backend API to disconnect wallet
      await fetch(`${API_BASE}/api/wallet/disconnect/${address}`, {
        method: 'POST',
      });

      setAddress('');
      setIsConnected(false);
      setBalance('0');
      localStorage.removeItem('wallet_address');
      if (onDisconnect) onDisconnect();

      toast({
        title: "Wallet Disconnected",
        description: "Your wallet has been disconnected",
      });
    } catch (error) {
      console.error('Failed to disconnect wallet:', error);
      // Still disconnect locally even if API call fails
      setAddress('');
      setIsConnected(false);
      setBalance('0');
      localStorage.removeItem('wallet_address');
      if (onDisconnect) onDisconnect();
    }
  };

  const copyAddress = () => {
    navigator.clipboard.writeText(address);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);

    toast({
      title: "Address Copied",
      description: "Wallet address copied to clipboard",
    });
  };

  const formatAddress = (addr: string) => {
    if (!addr) return '';
    return `${addr.substring(0, 8)}...${addr.substring(addr.length - 6)}`;
  };

  if (isConnected) {
    return (
      <Dialog>
        <DialogTrigger asChild>
          <Button variant="outline" className="gap-2">
            <Wallet className="h-4 w-4 text-green-600" />
            <span className="hidden sm:inline">{formatAddress(address)}</span>
            <span className="font-mono text-green-600">{balance} EGLD</span>
          </Button>
        </DialogTrigger>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Wallet Connected</DialogTitle>
            <DialogDescription>
              Your MultiversX wallet is connected and ready to use
            </DialogDescription>
          </DialogHeader>

          <div className="space-y-4">
            {/* Live Data Indicator */}
            <div className="bg-gradient-to-r from-green-50 to-blue-50 border border-green-200 rounded-lg p-3">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                <span className="text-xs font-semibold text-gray-900">Connected to Demo Devnet Wallet</span>
                <span className="text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded-full font-medium ml-auto">
                  LIVE API
                </span>
              </div>
            </div>

            <Card className="p-4 bg-green-50 border-green-200">
              <div className="flex items-center gap-2 text-green-700 mb-2">
                <Check className="h-5 w-5" />
                <span className="font-semibold">Connected</span>
              </div>

              <div className="space-y-3">
                <div>
                  <div className="text-xs text-gray-600 mb-1">Address</div>
                  <div className="flex items-center gap-2">
                    <code className="text-xs bg-white px-2 py-1 rounded border flex-1 truncate">
                      {address}
                    </code>
                    <Button
                      size="sm"
                      variant="ghost"
                      onClick={copyAddress}
                      className="h-7 w-7 p-0"
                    >
                      {copied ? <Check className="h-3 w-3 text-green-600" /> : <Copy className="h-3 w-3" />}
                    </Button>
                    <Button
                      size="sm"
                      variant="ghost"
                      onClick={() => window.open(`https://explorer.multiversx.com/accounts/${address}`, '_blank')}
                      className="h-7 w-7 p-0"
                    >
                      <ExternalLink className="h-3 w-3" />
                    </Button>
                  </div>
                </div>

                <div>
                  <div className="text-xs text-gray-600 mb-1">Balance</div>
                  <div className="text-2xl font-bold text-gray-900">
                    {balance} EGLD
                  </div>
                </div>
              </div>
            </Card>

            <Button
              variant="destructive"
              onClick={handleDisconnect}
              className="w-full"
            >
              <LogOut className="h-4 w-4 mr-2" />
              Disconnect Wallet
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    );
  }

  return (
    <Dialog open={showDialog} onOpenChange={setShowDialog}>
      <DialogTrigger asChild>
        <Button variant="gradient" className="gap-2">
          <Wallet className="h-4 w-4" />
          Connect Wallet
        </Button>
      </DialogTrigger>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Connect Your Wallet</DialogTitle>
          <DialogDescription>
            Choose your preferred method to connect to the MultiversX blockchain
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-3 mt-4">
          <Button
            variant="outline"
            className="w-full justify-start h-auto py-4"
            onClick={() => handleConnect('extension')}
            disabled={isLoading}
          >
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-full bg-blue-100 flex items-center justify-center">
                <Wallet className="h-5 w-5 text-blue-600" />
              </div>
              <div className="text-left">
                <div className="font-semibold">DeFi Wallet</div>
                <div className="text-xs text-gray-600">Browser extension</div>
              </div>
            </div>
          </Button>

          <Button
            variant="outline"
            className="w-full justify-start h-auto py-4"
            onClick={() => handleConnect('walletconnect')}
            disabled={isLoading}
          >
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-full bg-purple-100 flex items-center justify-center">
                <Wallet className="h-5 w-5 text-purple-600" />
              </div>
              <div className="text-left">
                <div className="font-semibold">WalletConnect</div>
                <div className="text-xs text-gray-600">Mobile wallet connection</div>
              </div>
            </div>
          </Button>

          <Button
            variant="outline"
            className="w-full justify-start h-auto py-4"
            onClick={() => handleConnect('ledger')}
            disabled={isLoading}
          >
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-full bg-green-100 flex items-center justify-center">
                <Wallet className="h-5 w-5 text-green-600" />
              </div>
              <div className="text-left">
                <div className="font-semibold">Ledger</div>
                <div className="text-xs text-gray-600">Hardware wallet</div>
              </div>
            </div>
          </Button>

          <Button
            variant="outline"
            className="w-full justify-start h-auto py-4"
            onClick={() => handleConnect('web')}
            disabled={isLoading}
          >
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-full bg-orange-100 flex items-center justify-center">
                <Wallet className="h-5 w-5 text-orange-600" />
              </div>
              <div className="text-left">
                <div className="font-semibold">Web Wallet</div>
                <div className="text-xs text-gray-600">MultiversX web wallet</div>
              </div>
            </div>
          </Button>
        </div>

        <div className="mt-4 p-3 bg-blue-50 rounded-lg flex gap-2 text-sm text-blue-900">
          <AlertCircle className="h-4 w-4 mt-0.5 flex-shrink-0" />
          <div className="text-xs">
            Make sure you have a MultiversX wallet installed and ready to connect.
            Never share your secret phrase or private keys with anyone.
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
}
