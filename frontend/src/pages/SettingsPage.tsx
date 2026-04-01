import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { getProviders } from '../api/client';
import { Card } from '../components/shared/Card';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import { Badge } from '../components/shared/Badge';
import { formatProviderFieldLabel } from '../utils/displayLabels';
import type { ProviderConfig } from '../types/api';

function providerStatus(provider: ProviderConfig): { label: string; variant: 'success' | 'warning' | 'neutral' } {
  const enabled = Boolean(provider.enabled ?? provider.active ?? true);
  if (enabled) return { label: 'Available', variant: 'success' };
  return { label: 'Needs attention', variant: 'warning' };
}

export function SettingsPage() {
  const [showTechnical, setShowTechnical] = useState(false);
  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ['providers'],
    queryFn: getProviders,
  });

  if (isLoading) return <LoadingSpinner message="Loading settings…" />;
  if (isError) {
    return (
      <EmptyState
        variant="error"
        title="Couldn’t load writing engine settings"
        message="Provider configuration is currently unavailable."
        detail="Retry to restore provider status."
        action={{ label: 'Retry', onClick: () => refetch() }}
      />
    );
  }

  const providers = data?.providers ?? [];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Settings</h1>
          <p className="page-subtitle">Manage connected writing engines and workspace behavior.</p>
        </div>
      </div>

      <Card title="Writing engines" subtitle="Provider status used by Workflow and Writing Studio.">
        <div className="flex items-center justify-between" style={{ marginBottom: '0.75rem' }}>
          <p className="text-sm text-muted">{providers.length} engine{providers.length === 1 ? '' : 's'} configured</p>
          <button className="btn btn-ghost btn-sm" onClick={() => setShowTechnical((v) => !v)}>
            {showTechnical ? 'Hide technical details' : 'Show technical details'}
          </button>
        </div>

        <div className="flex flex-col gap-3">
          {providers.map((provider) => {
            const status = providerStatus(provider);
            const technical = Object.entries(provider).filter(([k]) => !['provider_id', 'display_name', 'enabled', 'active'].includes(k));
            return (
              <div key={provider.provider_id} className="card" style={{ borderStyle: 'solid' }}>
                <div className="card-body">
                  <div className="flex items-center justify-between gap-2 flex-wrap" style={{ marginBottom: '0.375rem' }}>
                    <strong>{provider.display_name}</strong>
                    <Badge label={status.label} variant={status.variant} />
                  </div>
                  <p className="text-xs text-muted">Provider ID: {provider.provider_id}</p>
                  {showTechnical && technical.length > 0 && (
                    <div className="provider-details-grid" style={{ marginTop: '0.625rem' }}>
                      {technical.map(([key, value]) => (
                        <div key={key} className="provider-detail-row">
                          <span className="provider-detail-label">{formatProviderFieldLabel(key)}</span>
                          <span className="provider-detail-value">{typeof value === 'object' ? 'Configured' : String(value ?? '—')}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            );
          })}

          {providers.length === 0 && (
            <EmptyState
              title="No writing engines connected"
              message="Connect at least one provider to run guided workflows and Writing Studio actions."
              detail="Once configured, provider status and availability will appear here."
            />
          )}
        </div>
      </Card>
    </div>
  );
}
