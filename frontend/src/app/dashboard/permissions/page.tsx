'use client';

import { useEffect, useState } from 'react';
import { permissionsAPI } from '@/lib/api-client';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { useToast } from '@/hooks/use-toast';
import { format } from 'date-fns';

interface Permission {
  id: string;
  agent_id: string;
  max_trade_size: number;
  max_daily_volume: number;
  allowed_protocols: string[];
  granted_at: string;
  expires_at: string;
  revoked: boolean;
}

export default function PermissionsPage() {
  const { toast } = useToast();
  const [permissions, setPermissions] = useState<Permission[]>([]);
  const [loading, setLoading] = useState(true);
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [formData, setFormData] = useState({
    agent_id: '550e8400-e29b-41d4-a716-446655440000',
    max_trade_size: 100,
    max_daily_volume: 5000,
    allowed_protocols: 'xExchange',
    allowed_actions: 'swap,provide_liquidity',
    allowed_tokens: 'EGLD,USDC',
    max_slippage: 0.02,
    stop_loss: 0.15,
    max_leverage: 1.0,
    duration_hours: 24,
  });

  useEffect(() => {
    loadPermissions();
  }, []);

  const loadPermissions = async () => {
    try {
      const data = await permissionsAPI.list();
      setPermissions(data);
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail
        ? (typeof error.response.data.detail === 'string' ? error.response.data.detail : 'Failed to load permissions')
        : 'Failed to load permissions';

      toast({
        title: 'Error',
        description: errorMessage,
        variant: 'destructive',
      });
    } finally {
      setLoading(false);
    }
  };

  const handleGrant = async (e: React.FormEvent) => {
    e.preventDefault();

    try {
      await permissionsAPI.grant({
        agent_id: formData.agent_id,
        max_trade_size: formData.max_trade_size,
        max_daily_volume: formData.max_daily_volume,
        allowed_protocols: formData.allowed_protocols.split(',').map(s => s.trim()),
        allowed_actions: formData.allowed_actions.split(',').map(s => s.trim()),
        allowed_tokens: formData.allowed_tokens.split(',').map(s => s.trim()),
        max_slippage: formData.max_slippage,
        stop_loss: formData.stop_loss,
        max_leverage: formData.max_leverage,
        duration_hours: formData.duration_hours,
      });

      toast({
        title: 'Success',
        description: 'Permission granted successfully',
      });

      setIsDialogOpen(false);
      loadPermissions();
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail
        ? (typeof error.response.data.detail === 'string' ? error.response.data.detail : 'Failed to grant permission')
        : 'Failed to grant permission';

      toast({
        title: 'Error',
        description: errorMessage,
        variant: 'destructive',
      });
    }
  };

  const handleRevoke = async (permissionId: string) => {
    try {
      await permissionsAPI.revoke(permissionId);
      toast({
        title: 'Success',
        description: 'Permission revoked successfully',
      });
      loadPermissions();
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail
        ? (typeof error.response.data.detail === 'string' ? error.response.data.detail : 'Failed to revoke permission')
        : 'Failed to revoke permission';

      toast({
        title: 'Error',
        description: errorMessage,
        variant: 'destructive',
      });
    }
  };

  if (loading) {
    return <div>Loading permissions...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Permissions</h2>
          <p className="mt-1 text-sm text-gray-600">
            Manage AI agent permissions and access controls
          </p>
        </div>

        <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
          <DialogTrigger asChild>
            <Button>Grant New Permission</Button>
          </DialogTrigger>
          <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto bg-white">
            <DialogHeader>
              <DialogTitle className="text-xl font-bold text-gray-900">Grant Agent Permission</DialogTitle>
              <p className="text-sm text-gray-600 mt-2">Configure access controls and risk limits for your AI agent</p>
            </DialogHeader>
            <form onSubmit={handleGrant} className="space-y-5 mt-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="max_trade_size" className="text-sm font-medium text-gray-900">
                    Max Trade Size ($)
                  </Label>
                  <Input
                    id="max_trade_size"
                    type="number"
                    min="1"
                    step="0.01"
                    className="w-full"
                    value={formData.max_trade_size}
                    onChange={(e) => setFormData({ ...formData, max_trade_size: parseFloat(e.target.value) })}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="max_daily_volume" className="text-sm font-medium text-gray-900">
                    Max Daily Volume ($)
                  </Label>
                  <Input
                    id="max_daily_volume"
                    type="number"
                    min="1"
                    step="0.01"
                    className="w-full"
                    value={formData.max_daily_volume}
                    onChange={(e) => setFormData({ ...formData, max_daily_volume: parseFloat(e.target.value) })}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="allowed_protocols" className="text-sm font-medium text-gray-900">
                    Allowed Protocols
                  </Label>
                  <Input
                    id="allowed_protocols"
                    className="w-full"
                    value={formData.allowed_protocols}
                    onChange={(e) => setFormData({ ...formData, allowed_protocols: e.target.value })}
                    placeholder="xExchange"
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="allowed_tokens" className="text-sm font-medium text-gray-900">
                    Allowed Tokens
                  </Label>
                  <Input
                    id="allowed_tokens"
                    className="w-full"
                    value={formData.allowed_tokens}
                    onChange={(e) => setFormData({ ...formData, allowed_tokens: e.target.value })}
                    placeholder="EGLD,USDC"
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="max_slippage" className="text-sm font-medium text-gray-900">
                    Max Slippage
                  </Label>
                  <Input
                    id="max_slippage"
                    type="number"
                    min="0"
                    step="0.01"
                    className="w-full"
                    value={formData.max_slippage}
                    onChange={(e) => setFormData({ ...formData, max_slippage: parseFloat(e.target.value) })}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="duration_hours" className="text-sm font-medium text-gray-900">
                    Duration (hours)
                  </Label>
                  <Input
                    id="duration_hours"
                    type="number"
                    min="1"
                    step="1"
                    className="w-full"
                    value={formData.duration_hours}
                    onChange={(e) => setFormData({ ...formData, duration_hours: parseInt(e.target.value) })}
                  />
                </div>
              </div>
              <div className="pt-2">
                <Button type="submit" size="lg" className="w-full">Grant Permission</Button>
              </div>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      <div className="space-y-4">
        {permissions.map((permission) => (
          <Card key={permission.id} className="p-6">
            <div className="flex items-start justify-between">
              <div className="space-y-2">
                <div className="flex items-center gap-2">
                  <h3 className="font-semibold">Agent: {permission.agent_id.slice(0, 8)}...</h3>
                  <span className={`rounded-full px-2 py-1 text-xs ${permission.revoked ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'}`}>
                    {permission.revoked ? 'Revoked' : 'Active'}
                  </span>
                </div>
                <div className="grid grid-cols-2 gap-4 text-sm text-gray-600">
                  <div>Max Trade: ${permission.max_trade_size}</div>
                  <div>Daily Volume: ${permission.max_daily_volume}</div>
                  <div>Protocols: {permission.allowed_protocols.join(', ')}</div>
                  <div>Expires: {format(new Date(permission.expires_at), 'PPp')}</div>
                </div>
              </div>
              {!permission.revoked && (
                <Button
                  variant="destructive"
                  size="sm"
                  onClick={() => handleRevoke(permission.id)}
                >
                  Revoke
                </Button>
              )}
            </div>
          </Card>
        ))}

        {permissions.length === 0 && (
          <Card className="p-12 text-center">
            <p className="text-gray-600">No permissions granted yet</p>
            <p className="mt-2 text-sm text-gray-500">
              Click "Grant New Permission" to get started
            </p>
          </Card>
        )}
      </div>
    </div>
  );
}
