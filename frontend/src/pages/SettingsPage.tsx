import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { getProviders } from '../api/client';
import { Card } from '../components/shared/Card';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import { Badge } from '../components/shared/Badge';
import { formatProviderFieldLabel } from '../utils/displayLabels';
import { useAppStore } from '../store/appStore';
import type { ProviderConfig } from '../types/api';

function providerStatus(provider: ProviderConfig): { label: string; variant: 'success' | 'warning' | 'neutral' } {
  const enabled = Boolean(provider.enabled ?? provider.active ?? true);
  if (enabled) return { label: 'Available', variant: 'success' };
  return { label: 'Needs attention', variant: 'warning' };
}

const THEME_OPTIONS: Array<{ key: 'light' | 'dark' | 'system'; label: string; icon: string }> = [
  { key: 'light', label: 'Light', icon: '☀️' },
  { key: 'dark', label: 'Dark', icon: '🌙' },
  { key: 'system', label: 'System', icon: '💻' },
];

export function SettingsPage() {
  const [showTechnical, setShowTechnical] = useState(false);
  const theme = useAppStore((s) => s.theme);
  const setTheme = useAppStore((s) => s.setTheme);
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
          <p className="page-subtitle">Configure your writing engines and workspace preferences.</p>
        </div>
      </div>

      {/* Theme selection */}
      <Card title="Appearance" subtitle="Choose your preferred color theme.">
        <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
          {THEME_OPTIONS.map((option) => (
            <div key={option.key} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.25rem' }}>
              <button
                className="theme-toggle"
                onClick={() => setTheme(option.key)}
                style={theme === option.key ? { borderColor: 'var(--color-primary)', color: 'var(--color-primary)', fontWeight: 600 } : undefined}
              >
                <span>{option.icon}</span>
                <span>{option.label}</span>
              </button>
              {option.key === 'system' && (
                <span className="text-xs text-muted" style={{ textAlign: 'center' }}>
                  Matches your OS
                  {' (Currently: '}
                  {typeof window !== 'undefined' && window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'Dark' : 'Light'}
                  {')'}
                </span>
              )}
            </div>
          ))}
        </div>
      </Card>

      <div style={{ marginTop: 'var(--space-4)' }}>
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
              title="No writing engines available"
              message="Connect at least one writing engine to run guided workflows and Writing Studio actions."
              detail="Once a provider is configured, its status and availability will appear here."
            />
          )}
        </div>
      </Card>
      </div>
    </div>
  );
}
