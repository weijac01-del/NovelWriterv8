import type { RuntimeControlDetailResponse } from '../../types/api';

interface Props {
  detail: RuntimeControlDetailResponse;
}

const formatValue = (value: unknown): string => {
  if (Array.isArray(value)) return value.map((item) => formatValue(item)).join(', ');
  if (value && typeof value === 'object') {
    return Object.entries(value as Record<string, unknown>)
      .map(([k, v]) => `${k.replace(/_/g, ' ')}: ${String(v ?? '—')}`)
      .join('; ');
  }
  return String(value ?? '');
};

export function RuntimeControlDetailSummary({ detail }: Props) {
  const detailRecord = detail as unknown as Record<string, unknown>;
  const selectedLabelFromApi = typeof detailRecord.selected_label === 'string'
    ? (detailRecord.selected_label as string)
    : null;
  const selectedLabel = selectedLabelFromApi?.trim() || detail.selected_id?.trim() || 'Not selected yet';
  return (
    <div style={{ marginTop: 12, borderTop: '1px solid var(--color-border-subtle, #e5e7eb)', paddingTop: 12 }}>
      <p className="text-sm" style={{ fontWeight: 600 }}>{detail.label}</p>
      <p className="text-xs text-muted">{detail.summary}</p>
      <p className="text-xs text-muted">Current setting: {selectedLabel}</p>
      {!selectedLabelFromApi && detail.selected_id && (
        <p className="text-xs text-muted">Selection ID: {detail.selected_id}</p>
      )}
      {detail.provenance && (
        <p className="text-xs text-muted">
          Source: {detail.provenance.source ?? '—'} · Rights: {detail.provenance.rights ?? '—'}
        </p>
      )}
      {detail.source_path && <p className="text-xs text-muted">Source: {detail.source_path}</p>}
      {detail.default_behavior && <p className="text-xs text-muted">Default: {detail.default_behavior}</p>}
      {detail.downstream_effects.length > 0 && (
        <div style={{ marginTop: 6 }}>
          <p className="text-xs text-muted" style={{ fontWeight: 500 }}>Effects:</p>
          {detail.downstream_effects.map((effect) => (
            <p key={effect} className="text-xs text-muted" style={{ paddingLeft: 8 }}>• {effect}</p>
          ))}
        </div>
      )}
      {detail.payload_preview != null && (
        <div className="structured-data" style={{ marginTop: 10 }}>
          {typeof detail.payload_preview === 'object' && detail.payload_preview !== null
            ? Object.entries(detail.payload_preview as Record<string, unknown>).map(([key, value]) => (
              <div key={key} className="structured-data-row">
                <span className="structured-data-key">{key.replace(/_/g, ' ')}</span>
                <span className="structured-data-value">{formatValue(value)}</span>
              </div>
            ))
            : <div className="structured-data-row"><span className="structured-data-value">{formatValue(detail.payload_preview)}</span></div>
          }
        </div>
      )}
    </div>
  );
}
