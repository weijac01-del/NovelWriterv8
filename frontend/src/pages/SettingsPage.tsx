import { useQuery } from '@tanstack/react-query';
import { getProviders } from '../api/client';
import { Card } from '../components/shared/Card';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import { formatProviderFieldLabel } from '../utils/displayLabels';
import type { ProviderConfig } from '../types/api';

export function SettingsPage() {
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
        detail="Retry to restore provider details and runtime configuration."
        action={{ label: 'Retry', onClick: () => refetch() }}
      />
    );
  }

  const providers = data?.providers ?? [];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Writing Engine Settings</h1>
          <p className="page-subtitle">Configure your AI provider and preferences</p>
        </div>
      </div>

      <h2 className="font-semibold mb-4">
        Writing Engines ({providers.length})
      </h2>

      <div className="flex flex-col gap-4">
        {providers.map((provider: ProviderConfig) => {
          const extraKeys = Object.keys(provider).filter(
            (k) => k !== 'provider_id' && k !== 'display_name',
          );

          return (
            <Card key={provider.provider_id}>
              <div className="provider-card">
                <div className="provider-name">{provider.display_name}</div>
                <div className="provider-id text-mono text-sm text-muted">{provider.provider_id}</div>
                {extraKeys.length > 0 && (
                  <div className="provider-details-grid">
                    {extraKeys.map((key) => (
                      <div key={key} className="provider-detail-row">
                        <span className="provider-detail-label">
                          {formatProviderFieldLabel(key)}
                        </span>
                        <span className="provider-detail-value">
                          {String(provider[key] ?? '—')}
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </Card>
          );
        })}

        {providers.length === 0 && (
          <EmptyState
            title="No writing engines connected"
            message="Connect at least one provider to run guided workflows and Writing Studio actions."
            detail="Once a provider is configured, engine details will appear here."
          />
        )}
      </div>
    </div>
  );
}
