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

const linesToArray = (text: string): string[] => text.split('\n').filter(Boolean);
const arrayToLines = (arr: unknown): string =>
  Array.isArray(arr) ? (arr as string[]).join('\n') : '';

/**
 * Full chapter_outline_document child-doc editor.
 *
 * IMPORTANT: aria-labels "Chapter count", "Target word count", and "POV plan"
 * are preserved exactly — existing tests depend on them.
 */
export function ChapterOutlineEditor({ draft, onChange }: ChildDocEditorProps) {
  const str = (k: string) => (draft[k] as string) ?? '';
  const num = (k: string) => (draft[k] as number) ?? 0;

  return (
    <div className="flex flex-col gap-2">
      {/* Counts */}
      <div style={sectionHeadingStyle}>Structure</div>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
        <label className="text-xs" style={{ display: 'block' }}>
          Chapter count
          <input
            type="number"
            aria-label="Chapter count"
            style={fieldStyle}
            value={num('chapter_count')}
            min={0}
            onChange={(e) => onChange('chapter_count', Number(e.target.value))}
          />
        </label>
        <label className="text-xs" style={{ display: 'block' }}>
          Target word count
          <input
            type="number"
            aria-label="Target word count"
            style={fieldStyle}
            value={num('target_word_count')}
            min={0}
            onChange={(e) => onChange('target_word_count', Number(e.target.value))}
          />
        </label>
      </div>

      {/* POV & cadence */}
      <div style={sectionHeadingStyle}>POV & Pacing</div>
      <label className="text-xs" style={{ display: 'block' }}>
        POV plan
        <input
          aria-label="POV plan"
          style={fieldStyle}
          value={str('pov_plan')}
          onChange={(e) => onChange('pov_plan', e.target.value)}
        />
      </label>
      <label className="text-xs" style={{ display: 'block' }}>
        Cliffhanger cadence
        <input
          aria-label="Cliffhanger cadence"
          style={fieldStyle}
          value={str('cliffhanger_cadence')}
          onChange={(e) => onChange('cliffhanger_cadence', e.target.value)}
        />
      </label>

      {/* Chapter targets */}
      <div style={sectionHeadingStyle}>Chapter Targets</div>
      <label className="text-xs" style={{ display: 'block' }}>
        Chapter targets (one per line)
        <textarea
          aria-label="Chapter targets"
          style={{ ...fieldStyle, minHeight: 72 }}
          value={arrayToLines(draft.chapter_targets)}
          onChange={(e) => onChange('chapter_targets', linesToArray(e.target.value))}
        />
      </label>
    </div>
  );
}
