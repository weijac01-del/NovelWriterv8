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

function describePriority(value: unknown): string | null {
  if (typeof value === 'string') return value;
  const record = asRecord(value);
  if (!record) return null;
  const label = firstString(record, ['label', 'title', 'priority', 'name']) ?? 'Revision priority';
  const rationale = firstString(record, ['rationale', 'reason', 'summary', 'description']);
  const lane = firstString(record, ['lane', 'track', 'mode']);
  const severity = firstString(record, ['severity', 'weight']);
  const extras = [lane ? `Lane: ${lane}` : null, severity ? `Severity: ${severity}` : null, rationale].filter(Boolean).join(' — ');
  return extras ? `${label} — ${extras}` : label;
}

function stringList(value: unknown): string[] {
  if (!Array.isArray(value)) return [];
  return value
    .map((item) => {
      if (typeof item === 'string') return item;
      if (typeof item === 'number' || typeof item === 'boolean') return String(item);
      const record = asRecord(item);
      if (!record) return null;
      return firstString(record, ['label', 'title', 'name', 'summary', 'description', 'note']);
    })
    .filter((item): item is string => Boolean(item));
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

export function EditorialPostureSummary({ posture }: { posture: Record<string, unknown> }) {
  const rulePackId = firstString(posture, ['editorial_rule_pack_id', 'selected_editorial_rule_pack_id', 'rule_pack_id']);
  const revisionPriorities = asArray(posture.revision_priorities)
    .map((item) => describePriority(item))
    .filter((item): item is string => Boolean(item));
  const qaFocus = stringList(posture.qa_focus ?? posture.qa_expectations ?? posture.qa_emphasis);
  const repairBias = stringList(posture.repair_bias ?? posture.repair_preferences ?? posture.repair_lanes);
  const runtimeNotes = stringList(posture.runtime_control_notes ?? posture.control_notes ?? posture.notes);
  const nonRegressionConstraints = stringList(posture.non_regression_constraints);
  const releaseBundle = asRecord(posture.release_bundle);
  const requiredReleaseArtifacts = stringList(releaseBundle?.required_artifacts);
  const abstractionGuardrail = firstString(posture, ['abstraction_guardrail', 'rights_guardrail']);

  const hasContent = Boolean(
    rulePackId
      || revisionPriorities.length
      || qaFocus.length
      || repairBias.length
      || runtimeNotes.length
      || nonRegressionConstraints.length
      || requiredReleaseArtifacts.length
      || abstractionGuardrail,
  );

  if (!hasContent) {
    return <p className="text-xs text-muted">No structured editorial posture is attached to this packet yet.</p>;
  }

  return (
    <div style={{ marginTop: 6 }}>
      {rulePackId && (
        <div className="flex gap-2 flex-wrap" style={{ marginBottom: 8 }}>
          <Badge label={rulePackId} variant="info" />
        </div>
      )}
      {abstractionGuardrail && <p className="text-xs text-muted">{abstractionGuardrail}</p>}
      {renderList('Revision priorities', revisionPriorities)}
      {renderList('QA focus', qaFocus)}
      {renderList('Repair bias', repairBias)}
      {renderList('Runtime control notes', runtimeNotes)}
      {renderList('Non-regression constraints', nonRegressionConstraints)}
      {renderList('Release bundle requires', requiredReleaseArtifacts)}
    </div>
  );
}
