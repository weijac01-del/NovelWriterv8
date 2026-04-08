import type React from 'react';

export interface ChildDocEditorProps {
  draft: Record<string, unknown>;
  onChange: (field: string, value: unknown) => void;
}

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

const linesToArray = (text: string): string[] => text.split('\n').filter(Boolean);
const arrayToLines = (arr: unknown): string =>
  Array.isArray(arr) ? (arr as string[]).join('\n') : '';

/** Full market_positioning child-doc editor. */
export function MarketPositioningEditor({ draft, onChange }: ChildDocEditorProps) {
  const str = (k: string) => (draft[k] as string) ?? '';
  const tropeBundle = (draft.trope_bundle as { must: string[]; prefer: string[]; avoid: string[] }) ?? { must: [], prefer: [], avoid: [] };

  const handleTrope = (key: 'must' | 'prefer' | 'avoid', text: string) => {
    onChange('trope_bundle', { ...tropeBundle, [key]: linesToArray(text) });
  };

  return (
    <div className="flex flex-col gap-2">
      {/* Identity */}
      <div style={sectionHeadingStyle}>Genre & Identity</div>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
        <label className="text-xs" style={{ display: 'block' }}>
          Genre
          <input
            aria-label="Genre"
            style={fieldStyle}
            value={str('genre')}
            onChange={(e) => onChange('genre', e.target.value)}
          />
        </label>
        <label className="text-xs" style={{ display: 'block' }}>
          Subgenre
          <input
            aria-label="Subgenre"
            style={fieldStyle}
            value={str('subgenre')}
            onChange={(e) => onChange('subgenre', e.target.value)}
          />
        </label>
      </div>

      {/* Audience */}
      <label className="text-xs" style={{ display: 'block' }}>
        Audience segment
        <input
          aria-label="Audience segment"
          style={fieldStyle}
          value={str('audience_segment')}
          onChange={(e) => onChange('audience_segment', e.target.value)}
        />
      </label>

      {/* Promise */}
      <label className="text-xs" style={{ display: 'block' }}>
        Promise statement
        <textarea
          aria-label="Promise statement"
          style={{ ...fieldStyle, minHeight: 56 }}
          value={str('promise_statement')}
          onChange={(e) => onChange('promise_statement', e.target.value)}
        />
      </label>

      {/* Trope bundle */}
      <div style={sectionHeadingStyle}>Trope Bundle</div>
      <label className="text-xs" style={{ display: 'block' }}>
        Must-have tropes (one per line)
        <textarea
          aria-label="Must-have tropes"
          style={{ ...fieldStyle, minHeight: 52 }}
          value={arrayToLines(tropeBundle.must)}
          onChange={(e) => handleTrope('must', e.target.value)}
        />
      </label>
      <label className="text-xs" style={{ display: 'block' }}>
        Preferred tropes (one per line)
        <textarea
          aria-label="Preferred tropes"
          style={{ ...fieldStyle, minHeight: 52 }}
          value={arrayToLines(tropeBundle.prefer)}
          onChange={(e) => handleTrope('prefer', e.target.value)}
        />
      </label>
      <label className="text-xs" style={{ display: 'block' }}>
        Tropes to avoid (one per line)
        <textarea
          aria-label="Tropes to avoid"
          style={{ ...fieldStyle, minHeight: 52 }}
          value={arrayToLines(tropeBundle.avoid)}
          onChange={(e) => handleTrope('avoid', e.target.value)}
        />
      </label>

      {/* Comp titles */}
      <div style={sectionHeadingStyle}>Comp Titles</div>
      <label className="text-xs" style={{ display: 'block' }}>
        Comp titles (one per line)
        <textarea
          aria-label="Comp titles"
          style={{ ...fieldStyle, minHeight: 52 }}
          value={arrayToLines(draft.comps_shape)}
          onChange={(e) => onChange('comps_shape', linesToArray(e.target.value))}
        />
      </label>

      {/* Series */}
      <div style={sectionHeadingStyle}>Series Strategy</div>
      <label className="text-xs" style={{ display: 'block' }}>
        Series strategy
        <input
          aria-label="Series strategy"
          style={fieldStyle}
          value={str('series_strategy')}
          onChange={(e) => onChange('series_strategy', e.target.value)}
        />
      </label>
    </div>
  );
}
