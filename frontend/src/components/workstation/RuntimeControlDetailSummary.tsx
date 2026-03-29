import type { RuntimeControlDetailResponse } from '../../types/api';

interface Props {
  detail: RuntimeControlDetailResponse;
}

const formatValue = (value: unknown): string => {
  if (Array.isArray(value)) return value.map((item) => formatValue(item)).join(', ');
  if (value && typeof value === 'object') return JSON.stringify(value, null, 2);
  return String(value ?? '');
};

export function RuntimeControlDetailSummary({ detail }: Props) {
  return (
    <div style={{ marginTop: 12, borderTop: '1px solid var(--color-border-subtle, #e5e7eb)', paddingTop: 12 }}>
      <p><strong>{detail.label}</strong></p>
      <p className="text-xs text-muted">{detail.summary}</p>
      <p className="text-xs text-muted">Selected option: {detail.selected_id}</p>
      {detail.provenance && (
        <p className="text-xs text-muted">
          Source record: {detail.provenance.source ?? '—'} / {detail.provenance.rights ?? '—'}
        </p>
      )}
      {detail.gating_status && <p className="text-xs text-muted">Control mode: {detail.gating_status}</p>}
      {detail.default_behavior && <p className="text-xs text-muted">Default: {detail.default_behavior}</p>}
      {detail.downstream_effects.map((effect) => (
        <p key={effect} className="text-xs text-muted">{effect}</p>
      ))}
      {detail.provenance?.notes && <p className="text-xs text-muted">{detail.provenance.notes}</p>}
      {detail.source_path && <p className="text-xs text-muted">Source: {detail.source_path}</p>}
      {detail.payload_preview != null && (
        <pre className="code-block" style={{ maxHeight: 180, overflow: 'auto', marginTop: 10 }}>
          {formatValue(detail.payload_preview)}
        </pre>
      )}
    </div>
  );
}
