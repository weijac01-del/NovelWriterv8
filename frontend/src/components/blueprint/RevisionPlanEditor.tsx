import type React from 'react';
import type { ChildDocEditorProps } from './MarketPositioningEditor';

const fieldStyle: React.CSSProperties = {
  display: 'block', width: '100%', padding: '3px 6px',
  border: '1px solid var(--color-border, #d0d0d0)',
  borderRadius: 4, fontSize: '0.75rem',
};

const sectionHeadingStyle: React.CSSProperties = {
  fontWeight: 700, fontSize: '0.7rem', textTransform: 'uppercase',
  letterSpacing: '0.06em', color: 'var(--color-text-muted)', marginBottom: '0.4rem',
  marginTop: '0.75rem',
};

const cardStyle: React.CSSProperties = {
  border: '1px solid var(--color-border, #d0d0d0)',
  borderRadius: 6,
  padding: '0.5rem 0.6rem',
  background: 'var(--color-surface-raised, #f9fafb)',
  marginBottom: '0.4rem',
};

interface Priority {
  priority: string;
  goal: string;
  guardrail: string;
}

const linesToArray = (text: string): string[] => text.split('\n').filter(Boolean);
const arrayToLines = (arr: unknown): string =>
  Array.isArray(arr) ? (arr as string[]).join('\n') : '';

/**
 * Full revision_plan child-doc editor.
 *
 * IMPORTANT: aria-label "Non-regression constraints" is preserved — existing tests depend on it.
 */
export function RevisionPlanEditor({ draft, onChange }: ChildDocEditorProps) {
  const priorities: Priority[] = (draft.priorities as Priority[]) ?? [];

  const updatePriority = (idx: number, field: keyof Priority, value: string) => {
    const updated = priorities.map((p, i) => i === idx ? { ...p, [field]: value } : p);
    onChange('priorities', updated);
  };

  const addPriority = () => {
    onChange('priorities', [...priorities, { priority: '', goal: '', guardrail: '' }]);
  };

  const removePriority = (idx: number) => {
    onChange('priorities', priorities.filter((_, i) => i !== idx));
  };

  return (
    <div className="flex flex-col gap-2">
      {/* Priorities */}
      <div style={sectionHeadingStyle}>Revision Priorities</div>

      {priorities.length === 0 && (
        <p className="text-xs text-muted" style={{ marginBottom: '0.25rem' }}>No priorities yet. Add one below.</p>
      )}

      {priorities.map((p, idx) => (
        <div key={idx} style={cardStyle}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem' }}>
            <span className="text-xs" style={{ fontWeight: 600 }}>{p.priority || `Priority ${idx + 1}`}</span>
            <button
              type="button"
              className="btn btn-ghost btn-sm"
              style={{ fontSize: '0.7rem', padding: '1px 6px' }}
              data-testid={`revision-plan-remove-priority-${idx}`}
              onClick={() => removePriority(idx)}
            >
              Remove
            </button>
          </div>
          <div className="flex flex-col gap-1">
            <label className="text-xs" style={{ display: 'block' }}>
              Priority label
              <input
                aria-label={`Priority ${idx + 1} label`}
                data-testid={`revision-plan-priority-label-${idx}`}
                style={fieldStyle}
                value={p.priority}
                onChange={(e) => updatePriority(idx, 'priority', e.target.value)}
              />
            </label>
            <label className="text-xs" style={{ display: 'block' }}>
              Goal
              <textarea
                aria-label={`Priority ${idx + 1} goal`}
                style={{ ...fieldStyle, minHeight: 48 }}
                value={p.goal}
                onChange={(e) => updatePriority(idx, 'goal', e.target.value)}
              />
            </label>
            <label className="text-xs" style={{ display: 'block' }}>
              Guardrail
              <textarea
                aria-label={`Priority ${idx + 1} guardrail`}
                style={{ ...fieldStyle, minHeight: 40 }}
                value={p.guardrail}
                onChange={(e) => updatePriority(idx, 'guardrail', e.target.value)}
              />
            </label>
          </div>
        </div>
      ))}

      <button
        type="button"
        className="btn btn-secondary btn-sm"
        data-testid="revision-plan-add-priority"
        onClick={addPriority}
        style={{ alignSelf: 'flex-start' }}
      >
        + Add priority
      </button>

      {/* Non-regression constraints */}
      <div style={sectionHeadingStyle}>Non-Regression Constraints</div>
      <label className="text-xs" style={{ display: 'block' }}>
        Non-regression constraints (one per line)
        <textarea
          aria-label="Non-regression constraints"
          style={{ ...fieldStyle, minHeight: 64 }}
          value={arrayToLines(draft.non_regression_constraints)}
          onChange={(e) => onChange('non_regression_constraints', linesToArray(e.target.value))}
        />
      </label>
    </div>
  );
}
