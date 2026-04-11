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

interface WorldRule {
  rule_id: string;
  domain: string;
  rule: string;
  cost: string;
  exception: string;
  enforcement_notes: string;
}

const stableToken = () => Math.random().toString(36).slice(2, 8).toUpperCase();
const newRuleId = () => `WRLD-${stableToken()}`;

const linesToArray = (text: string): string[] => text.split('\n').filter(Boolean);
const arrayToLines = (arr: unknown): string =>
  Array.isArray(arr) ? (arr as string[]).join('\n') : '';

/** Full world_setting child-doc editor. */
export function WorldSettingEditor({ draft, onChange }: ChildDocEditorProps) {
  const str = (k: string) => (draft[k] as string) ?? '';
  const worldRules: WorldRule[] = (draft.world_rules as WorldRule[]) ?? [];

  const updateRule = (idx: number, field: keyof WorldRule, value: string) => {
    const updated = worldRules.map((r, i) => i === idx ? { ...r, [field]: value } : r);
    onChange('world_rules', updated);
  };

  const addRule = () => {
    onChange('world_rules', [
      ...worldRules,
      { rule_id: newRuleId(), domain: '', rule: '', cost: '', exception: '', enforcement_notes: '' },
    ]);
  };

  const removeRule = (idx: number) => {
    onChange('world_rules', worldRules.filter((_, i) => i !== idx));
  };

  return (
    <div className="flex flex-col gap-2">
      {/* Overview */}
      <div style={sectionHeadingStyle}>Setting Overview</div>
      <label className="text-xs" style={{ display: 'block' }}>
        Setting overview
        <textarea
          aria-label="Setting overview"
          style={{ ...fieldStyle, minHeight: 72 }}
          value={str('setting_overview')}
          onChange={(e) => onChange('setting_overview', e.target.value)}
        />
      </label>

      {/* Locations */}
      <div style={sectionHeadingStyle}>Locations</div>
      <label className="text-xs" style={{ display: 'block' }}>
        Locations (one per line)
        <textarea
          aria-label="Locations"
          style={{ ...fieldStyle, minHeight: 56 }}
          value={arrayToLines(draft.locations)}
          onChange={(e) => onChange('locations', linesToArray(e.target.value))}
        />
      </label>

      {/* World Rules */}
      <div style={sectionHeadingStyle}>World Rules</div>

      {worldRules.length === 0 && (
        <p className="text-xs text-muted" style={{ marginBottom: '0.25rem' }}>No world rules yet. Add one below.</p>
      )}

      {worldRules.map((wr, idx) => (
        <div key={wr.rule_id || idx} style={cardStyle}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem' }}>
            <span className="text-xs" style={{ fontWeight: 600 }}>{wr.domain || `Rule ${idx + 1}`}</span>
            <button
              type="button"
              className="btn btn-ghost btn-sm"
              style={{ fontSize: '0.7rem', padding: '1px 6px' }}
              data-testid={`world-setting-remove-rule-${idx}`}
              onClick={() => removeRule(idx)}
            >
              Remove
            </button>
          </div>
          <div className="flex flex-col gap-1">
            <label className="text-xs" style={{ display: 'block' }}>
              Domain
              <input
                aria-label="Rule domain"
                data-testid={`world-setting-rule-domain-${idx}`}
                style={fieldStyle}
                value={wr.domain}
                onChange={(e) => updateRule(idx, 'domain', e.target.value)}
              />
            </label>
            <label className="text-xs" style={{ display: 'block' }}>
              Rule
              <textarea
                aria-label="Rule description"
                style={{ ...fieldStyle, minHeight: 44 }}
                value={wr.rule}
                onChange={(e) => updateRule(idx, 'rule', e.target.value)}
              />
            </label>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.35rem' }}>
              <label className="text-xs" style={{ display: 'block' }}>
                Cost
                <input
                  aria-label="Rule cost"
                  style={fieldStyle}
                  value={wr.cost}
                  onChange={(e) => updateRule(idx, 'cost', e.target.value)}
                />
              </label>
              <label className="text-xs" style={{ display: 'block' }}>
                Exception
                <input
                  aria-label="Rule exception"
                  style={fieldStyle}
                  value={wr.exception}
                  onChange={(e) => updateRule(idx, 'exception', e.target.value)}
                />
              </label>
            </div>
            <label className="text-xs" style={{ display: 'block' }}>
              Enforcement notes
              <textarea
                aria-label="Rule enforcement notes"
                style={{ ...fieldStyle, minHeight: 40 }}
                value={wr.enforcement_notes}
                onChange={(e) => updateRule(idx, 'enforcement_notes', e.target.value)}
              />
            </label>
          </div>
        </div>
      ))}

      <button
        type="button"
        className="btn btn-secondary btn-sm"
        data-testid="world-setting-add-rule"
        onClick={addRule}
        style={{ alignSelf: 'flex-start' }}
      >
        + Add world rule
      </button>

      {/* Legacy flat rules */}
      <div style={sectionHeadingStyle}>General Rules</div>
      <label className="text-xs" style={{ display: 'block' }}>
        General rules (one per line)
        <textarea
          aria-label="General rules"
          style={{ ...fieldStyle, minHeight: 44 }}
          value={arrayToLines(draft.rules)}
          onChange={(e) => onChange('rules', linesToArray(e.target.value))}
        />
      </label>
    </div>
  );
}
