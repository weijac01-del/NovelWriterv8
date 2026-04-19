import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Moon, Sun, ChevronDown, ChevronUp } from 'lucide-react';
import { toast } from 'sonner';
import { getProviders } from '../api/client';
import { Card } from '../components/shared/Card';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import { Badge } from '../components/shared/Badge';
import { formatProviderFieldLabel } from '../utils/displayLabels';
import { useAppStore, type ThemePreference } from '../store/appStore';
import type { ProviderConfig } from '../types/api';

// All provider config keys that must be excluded from the user-facing technical
// details panel. Includes standard non-display fields (provider_id, display_name,
// enabled, active) plus internal implementation keys that must never be surfaced
// to users (engine type, mock posture, connection type, runtime mode, etc.).
const INTERNAL_PROVIDER_KEYS = new Set([
  'provider_id', 'display_name', 'enabled', 'active',
  'provider_type', 'engine_type', 'mock_mode', 'connection_type',
  'runtime_mode', 'connection_posture', 'is_mock', 'use_mock',
]);

function providerStatus(provider: ProviderConfig): { label: string; variant: 'success' | 'warning' | 'neutral' } {
  const enabled = Boolean(provider.enabled ?? provider.active ?? true);
  if (enabled) return { label: 'Ready', variant: 'success' };
  return { label: 'Unavailable', variant: 'warning' };
}

function formatProviderValue(key: string, value: unknown): string {
  if (value == null || value === '') return 'Not set';
  if (typeof value === 'boolean') return value ? 'Enabled' : 'Disabled';
  if (typeof value === 'number') return String(value);
  if (typeof value === 'object') return 'Configured';

  const normalized = String(value).trim();
  if (!normalized) return 'Not set';
  if (/^(true|false)$/i.test(normalized)) return normalized.toLowerCase() === 'true' ? 'Enabled' : 'Disabled';

  if (key.toLowerCase().includes('endpoint')) return `Connected to ${normalized}`;
  if (key.toLowerCase().includes('model')) return normalized;
  if (key.toLowerCase().includes('key')) return 'Saved';

  return normalized;
}

const THEME_OPTIONS: Array<{ key: ThemePreference; label: string; Icon: typeof Sun; description: string }> = [
  { key: 'light', label: 'Light', Icon: Sun, description: 'Bright canvas for daytime writing.' },
  { key: 'dark', label: 'Dark', Icon: Moon, description: 'Low-glare view for long sessions.' },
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
        title="Couldn’t load writing tool settings"
        message="Your writing tool configuration is temporarily unavailable."
        detail="Retry to restore your available tools."
        action={{ label: 'Retry', onClick: () => refetch() }}
      />
    );
  }

  const providers = data?.providers ?? [];
  const availableProviders = providers.filter((provider) => providerStatus(provider).variant === 'success').length;

  return (
    <div className="settings-page">
      <div className="page-header">
        <div>
          <h1 className="page-title">Settings</h1>
          <p className="page-subtitle">Choose your appearance and manage your writing tools.</p>
        </div>
      </div>

      <Card title="Appearance" subtitle="Pick the theme you want while writing.">
        <div className="appearance-segmented-control" role="tablist" aria-label="Theme appearance">
          {THEME_OPTIONS.map((option) => {
            const active = theme === option.key;
            return (
              <button
                key={option.key}
                className={`theme-toggle-segment ${active ? 'active' : ''}`}
                role="tab"
                aria-selected={active}
                onClick={() => {
                  setTheme(option.key);
                  toast.success(`Appearance saved: ${option.label} theme.`, { id: 'settings-theme-saved' });
                }}
              >
                <span className="theme-toggle-icon" aria-hidden="true"><option.Icon size={16} /></span>
                <span className="theme-toggle-content">
                  <span className="theme-toggle-label">{option.label}</span>
                  <span className="theme-toggle-description">{option.description}</span>
                </span>
              </button>
            );
          })}
        </div>
      </Card>

      <div className="settings-writing-tools-section">
        <Card title="Writing tools" subtitle="Choose which writing tools are ready when you start a session.">
          <div className="settings-engine-header">
            <p className="settings-engine-summary">
              <strong>{availableProviders}</strong> ready now · <strong>{providers.length}</strong> connected
            </p>
            <button
              className={`btn btn-ghost btn-sm settings-advanced-toggle ${showTechnical ? 'is-open' : ''}`}
              onClick={() => setShowTechnical((v) => !v)}
              aria-expanded={showTechnical}
            >
              {showTechnical ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
              <span>{showTechnical ? 'Hide technical details' : 'Show technical details'}</span>
            </button>
          </div>
          <p className="settings-engine-intro">These tools become available in Workflow and Writing Studio when they are ready.</p>

          <div className="settings-engine-list">
            {providers.map((provider) => {
              const status = providerStatus(provider);
              const technical = Object.entries(provider).filter(([k]) => !INTERNAL_PROVIDER_KEYS.has(k));
              return (
                <section key={provider.provider_id} className="settings-engine-card" aria-label={`${provider.display_name} settings`}>
                  <div className="settings-engine-card-header">
                    <strong>{provider.display_name}</strong>
                    <Badge label={status.label} variant={status.variant} />
                  </div>
                  <p className="settings-engine-hint">{status.label === 'Ready' ? 'Use this tool for drafting and revision help.' : 'This tool is saved but currently unavailable.'}</p>
                  {showTechnical && technical.length > 0 && (
                    <div className="provider-details-grid settings-provider-details-grid">
                      {technical.map(([key, value]) => (
                        <div key={key} className="provider-detail-row settings-provider-detail-row">
                          <span className="provider-detail-label">{formatProviderFieldLabel(key)}</span>
                          <span className="provider-detail-value">{formatProviderValue(key, value)}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </section>
              );
            })}

            {providers.length === 0 && (
                <EmptyState
                  title="No writing tools available"
                message="Connect at least one writing tool to start Workflow or Writing Studio sessions."
                detail="Once connected, tools will appear here with availability status."
              />
            )}
          </div>
        </Card>
      </div>
    </div>
  );
}
