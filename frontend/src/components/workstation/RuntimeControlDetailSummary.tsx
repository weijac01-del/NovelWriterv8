import type { RuntimeControlDetailResponse } from '../../types/api';
import { Badge } from '../shared/Badge';

type UnknownRecord = Record<string, unknown>;

function asRecord(value: unknown): UnknownRecord | null {
  if (!value || typeof value !== 'object' || Array.isArray(value)) return null;
  return value as UnknownRecord;
}

function asArray(value: unknown): unknown[] {
  return Array.isArray(value) ? value : [];
}

function firstString(record: UnknownRecord | null, keys: string[]): string | null {
  if (!record) return null;
  for (const key of keys) {
    const value = record[key];
    if (typeof value === 'string' && value.trim()) return value.trim();
  }
  return null;
}

function stringList(value: unknown): string[] {
  if (!Array.isArray(value)) return [];
  return value
    .map((item) => describeItem(item))
    .filter((item): item is string => Boolean(item));
}

function describeItem(value: unknown): string | null {
  if (typeof value === 'string') return value;
  if (typeof value === 'number' || typeof value === 'boolean') return String(value);
  const record = asRecord(value);
  if (!record) return null;

  const label = firstString(record, ['rule', 'label', 'title', 'name', 'question', 'id']) ?? 'Structured item';
  const summary = firstString(record, ['summary', 'description', 'rationale', 'notes']);
  const severity = firstString(record, ['severity', 'weight', 'priority']);
  const qualifier = [summary, severity ? `Severity: ${severity}` : null].filter(Boolean).join(' — ');
  return qualifier ? `${label} — ${qualifier}` : label;
}

function renderList(title: string, items: string[]) {
  if (items.length === 0) return null;
  return (
    <div style={{ marginTop: 10 }}>
      <p><strong>{title}</strong></p>
      {items.map((item) => (
        <p key={`${title}-${item}`} className="text-xs text-muted">{item}</p>
      ))}
    </div>
  );
}

export function RuntimeControlDetailSummary({ detail }: { detail: RuntimeControlDetailResponse }) {
  const payload = asRecord(detail.payload_preview);
  if (!payload) return null;

  const metadata = asRecord(payload.metadata);
  const applicability = asRecord(payload.applicability);
  const ruleItems = stringList(payload.rules);
  const diagnosticQuestions = stringList(payload.diagnostic_questions);
  const sourceTrace = stringList(payload.source_trace);
  const applicabilityLines = [
    asArray(applicability?.scene_types).length ? `Scene types: ${asArray(applicability?.scene_types).join(', ')}` : null,
    asArray(applicability?.genres).length ? `Genres: ${asArray(applicability?.genres).join(', ')}` : null,
    asArray(applicability?.pov_modes).length ? `POV modes: ${asArray(applicability?.pov_modes).join(', ')}` : null,
  ].filter((item): item is string => Boolean(item));

  const badges = [
    firstString(metadata, ['id']),
    firstString(metadata, ['status']),
    typeof payload.function === 'string' ? payload.function : null,
  ].filter((item): item is string => Boolean(item));

  const abstractionOnly = detail.gating_status?.includes('abstraction')
    || detail.provenance?.rights === 'unknown'
    || detail.provenance?.notes?.toLowerCase().includes('abstraction')
    || detail.provenance?.notes?.toLowerCase().includes('structured guidance');

  const goal = typeof payload.goal === 'string' ? payload.goal : null;
  const notes = detail.provenance?.notes ?? null;
  const hasCuratedContent = Boolean(goal || ruleItems.length || diagnosticQuestions.length || sourceTrace.length || applicabilityLines.length || badges.length || abstractionOnly);

  return (
    <div style={{ marginTop: 10 }}>
      {badges.length > 0 && (
        <div className="flex gap-2 flex-wrap" style={{ marginBottom: 8 }}>
          {badges.map((badge) => (
            <Badge key={badge} label={badge} variant="info" />
          ))}
        </div>
      )}
      {goal && <p className="text-xs text-muted">Goal: {goal}</p>}
      {abstractionOnly && (
        <p className="text-xs text-muted">
          Abstraction-only guardrail: this editorial control is surfaced as structured guidance and governance metadata, not as direct text-generation fuel.
        </p>
      )}
      {notes && <p className="text-xs text-muted">{notes}</p>}
      {renderList('Active rules', ruleItems)}
      {renderList('Diagnostic questions', diagnosticQuestions)}
      {renderList('Applicability', applicabilityLines)}
      {renderList('Source trace', sourceTrace)}
      {!hasCuratedContent && detail.payload_preview != null && (
        <pre className="code-block" style={{ maxHeight: 180, overflow: 'auto', marginTop: 10 }}>
          {JSON.stringify(detail.payload_preview, null, 2)}
        </pre>
      )}
    </div>
  );
}
