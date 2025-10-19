/**
 * WebSocket connection status indicator component
 */
'use client';

import { Wifi, WifiOff, AlertCircle, Loader2 } from 'lucide-react';
import { useWebSocketStatus } from '@/hooks/useWebSocket';

export function ConnectionStatus() {
  const { status, isConnected } = useWebSocketStatus();

  const getStatusConfig = () => {
    switch (status) {
      case 'connected':
        return {
          icon: Wifi,
          text: 'Live',
          className: 'text-green-600 bg-green-50',
          iconClassName: 'text-green-600'
        };
      case 'connecting':
        return {
          icon: Loader2,
          text: 'Connecting...',
          className: 'text-yellow-600 bg-yellow-50',
          iconClassName: 'text-yellow-600 animate-spin'
        };
      case 'disconnected':
        return {
          icon: WifiOff,
          text: 'Offline',
          className: 'text-gray-600 bg-gray-50',
          iconClassName: 'text-gray-600'
        };
      case 'error':
        return {
          icon: AlertCircle,
          text: 'Error',
          className: 'text-red-600 bg-red-50',
          iconClassName: 'text-red-600'
        };
      default:
        return {
          icon: WifiOff,
          text: 'Offline',
          className: 'text-gray-600 bg-gray-50',
          iconClassName: 'text-gray-600'
        };
    }
  };

  const config = getStatusConfig();
  const Icon = config.icon;

  return (
    <div className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium ${config.className}`}>
      <Icon className={`h-3.5 w-3.5 ${config.iconClassName}`} />
      <span>{config.text}</span>
      {isConnected && (
        <span className="flex h-2 w-2 relative">
          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
          <span className="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
        </span>
      )}
    </div>
  );
}

export function ConnectionStatusBadge() {
  const { isConnected } = useWebSocketStatus();

  return (
    <div className="inline-flex items-center gap-2">
      <div className={`h-2 w-2 rounded-full ${isConnected ? 'bg-green-500' : 'bg-gray-400'}`} />
      <span className="text-xs text-gray-600">
        {isConnected ? 'Real-time' : 'Polling'}
      </span>
    </div>
  );
}
