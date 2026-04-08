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

/** Full story_structure child-doc editor. */
export function StoryStructureEditor({ draft, onChange }: ChildDocEditorProps) {
  const str = (k: string) => (draft[k] as string) ?? '';
  const num = (k: string) => (draft[k] as number) ?? 0;

  return (
    <div className="flex flex-col gap-2">
      {/* Model & Framework */}
      <div style={sectionHeadingStyle}>Beat Model & Framework</div>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
        <label className="text-xs" style={{ display: 'block' }}>
          Beat model
          <input
            aria-label="Beat model"
            style={fieldStyle}
            value={str('beat_model')}
            onChange={(e) => onChange('beat_model', e.target.value)}
          />
        </label>
        <label className="text-xs" style={{ display: 'block' }}>
          Framework ID
          <input
            aria-label="Framework ID"
            style={fieldStyle}
            value={str('framework_id')}
            onChange={(e) => onChange('framework_id', e.target.value || null)}
          />
        </label>
      </div>

      <label className="text-xs" style={{ display: 'block' }}>
        Framework notes
        <textarea
          aria-label="Framework notes"
          style={{ ...fieldStyle, minHeight: 52 }}
          value={str('framework_notes')}
          onChange={(e) => onChange('framework_notes', e.target.value || null)}
        />
      </label>

      {/* Act summaries */}
      <div style={sectionHeadingStyle}>Act Structure</div>
      <label className="text-xs" style={{ display: 'block' }}>
        Act summaries (one per line)
        <textarea
          aria-label="Act summaries"
          style={{ ...fieldStyle, minHeight: 72 }}
          value={arrayToLines(draft.act_summaries)}
          onChange={(e) => onChange('act_summaries', linesToArray(e.target.value))}
        />
      </label>

      {/* Turning points */}
      <div style={sectionHeadingStyle}>Turning Points</div>
      <label className="text-xs" style={{ display: 'block' }}>
        Midpoint turn
        <textarea
          aria-label="Midpoint turn"
          style={{ ...fieldStyle, minHeight: 52 }}
          value={str('midpoint_turn')}
          onChange={(e) => onChange('midpoint_turn', e.target.value)}
        />
      </label>
      <label className="text-xs" style={{ display: 'block' }}>
        Climax design
        <textarea
          aria-label="Climax design"
          style={{ ...fieldStyle, minHeight: 52 }}
          value={str('climax_design')}
          onChange={(e) => onChange('climax_design', e.target.value)}
        />
      </label>

      {/* Theme & Twists */}
      <div style={sectionHeadingStyle}>Theme & Twists</div>
      <label className="text-xs" style={{ display: 'block' }}>
        Theme statement
        <textarea
          aria-label="Theme statement"
          style={{ ...fieldStyle, minHeight: 56 }}
          value={str('theme_statement')}
          onChange={(e) => onChange('theme_statement', e.target.value)}
        />
      </label>
      <label className="text-xs" style={{ display: 'block' }}>
        Twist budget
        <input
          type="number"
          aria-label="Twist budget"
          style={fieldStyle}
          value={num('twist_budget')}
          min={0}
          onChange={(e) => onChange('twist_budget', Number(e.target.value))}
        />
      </label>
    </div>
  );
}
