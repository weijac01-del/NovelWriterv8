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

interface Character {
  character_id: string;
  name: string;
  role: string;
  wants: string;
  needs: string;
  wound: string;
  arc: string;
}

interface Relationship {
  relationship_id: string;
  character_ids: string[];
  label: string;
  dynamic: string;
  public_face: string;
  hidden_tension: string;
  constraints: string[];
}

const stableToken = () => Math.random().toString(36).slice(2, 8).toUpperCase();
const newCharId = () => `CHAR-${stableToken()}`;
const newRelId  = () => `REL-${stableToken()}`;

const linesToArray = (text: string): string[] => text.split('\n').filter(Boolean);
const arrayToLines = (arr: unknown): string =>
  Array.isArray(arr) ? (arr as string[]).join('\n') : '';

/** Full character_document child-doc editor. No raw JSON textarea. */
export function CharacterDocumentEditor({ draft, onChange }: ChildDocEditorProps) {
  const characters: Character[] = (draft.characters as Character[]) ?? [];
  const relationships: Relationship[] = (draft.relationships as Relationship[]) ?? [];

  const updateChar = (idx: number, field: keyof Character, value: string) => {
    const updated = characters.map((c, i) => i === idx ? { ...c, [field]: value } : c);
    onChange('characters', updated);
  };

  const addCharacter = () => {
    onChange('characters', [
      ...characters,
      { character_id: newCharId(), name: '', role: '', wants: '', needs: '', wound: '', arc: '' },
    ]);
  };

  const removeCharacter = (idx: number) => {
    onChange('characters', characters.filter((_, i) => i !== idx));
  };

  const updateRel = (idx: number, field: keyof Omit<Relationship, 'constraints' | 'character_ids'>, value: string) => {
    const updated = relationships.map((r, i) => i === idx ? { ...r, [field]: value } : r);
    onChange('relationships', updated);
  };

  const updateRelConstraints = (idx: number, text: string) => {
    const updated = relationships.map((r, i) =>
      i === idx ? { ...r, constraints: linesToArray(text) } : r,
    );
    onChange('relationships', updated);
  };

  const updateRelCharIds = (idx: number, value: string) => {
    const ids = value.split(',').map((s) => s.trim()).filter(Boolean);
    const updated = relationships.map((r, i) => i === idx ? { ...r, character_ids: ids } : r);
    onChange('relationships', updated);
  };

  const addRelationship = () => {
    onChange('relationships', [
      ...relationships,
      { relationship_id: newRelId(), character_ids: [], label: '', dynamic: '', public_face: '', hidden_tension: '', constraints: [] },
    ]);
  };

  const removeRelationship = (idx: number) => {
    onChange('relationships', relationships.filter((_, i) => i !== idx));
  };

  return (
    <div className="flex flex-col gap-2">
      {/* Characters */}
      <div style={sectionHeadingStyle}>Characters</div>

      {characters.length === 0 && (
        <p className="text-xs text-muted" style={{ marginBottom: '0.25rem' }}>No characters yet. Add one below.</p>
      )}

      {characters.map((char, idx) => (
        <div key={char.character_id || idx} style={cardStyle}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem' }}>
            <span className="text-xs" style={{ fontWeight: 600 }}>{char.name || `Character ${idx + 1}`}</span>
            <button
              type="button"
              className="btn btn-ghost btn-sm"
              style={{ fontSize: '0.7rem', padding: '1px 6px' }}
              data-testid={`character-editor-remove-${idx}`}
              onClick={() => removeCharacter(idx)}
            >
              Remove
            </button>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.35rem' }}>
            <label className="text-xs" style={{ display: 'block' }}>
              Name
              <input
                aria-label="Character name"
                data-testid={`character-editor-name-${idx}`}
                style={fieldStyle}
                value={char.name}
                onChange={(e) => updateChar(idx, 'name', e.target.value)}
              />
            </label>
            <label className="text-xs" style={{ display: 'block' }}>
              Role
              <input
                aria-label="Character role"
                style={fieldStyle}
                value={char.role}
                onChange={(e) => updateChar(idx, 'role', e.target.value)}
              />
            </label>
            <label className="text-xs" style={{ display: 'block' }}>
              Wants
              <input
                aria-label="Character wants"
                style={fieldStyle}
                value={char.wants}
                onChange={(e) => updateChar(idx, 'wants', e.target.value)}
              />
            </label>
            <label className="text-xs" style={{ display: 'block' }}>
              Needs
              <input
                aria-label="Character needs"
                style={fieldStyle}
                value={char.needs}
                onChange={(e) => updateChar(idx, 'needs', e.target.value)}
              />
            </label>
            <label className="text-xs" style={{ display: 'block' }}>
              Wound
              <input
                aria-label="Character wound"
                style={fieldStyle}
                value={char.wound}
                onChange={(e) => updateChar(idx, 'wound', e.target.value)}
              />
            </label>
            <label className="text-xs" style={{ display: 'block' }}>
              Arc
              <input
                aria-label="Character arc"
                style={fieldStyle}
                value={char.arc}
                onChange={(e) => updateChar(idx, 'arc', e.target.value)}
              />
            </label>
          </div>
        </div>
      ))}

      <button
        type="button"
        className="btn btn-secondary btn-sm"
        data-testid="character-editor-add-character"
        onClick={addCharacter}
        style={{ alignSelf: 'flex-start' }}
      >
        + Add character
      </button>

      {/* Relationships */}
      <div style={sectionHeadingStyle}>Relationships</div>

      {relationships.length === 0 && (
        <p className="text-xs text-muted" style={{ marginBottom: '0.25rem' }}>No relationships yet. Add one below.</p>
      )}

      {relationships.map((rel, idx) => (
        <div key={rel.relationship_id || idx} style={cardStyle}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem' }}>
            <span className="text-xs" style={{ fontWeight: 600 }}>{rel.label || `Relationship ${idx + 1}`}</span>
            <button
              type="button"
              className="btn btn-ghost btn-sm"
              style={{ fontSize: '0.7rem', padding: '1px 6px' }}
              data-testid={`relationship-editor-remove-${idx}`}
              onClick={() => removeRelationship(idx)}
            >
              Remove
            </button>
          </div>
          <div className="flex flex-col gap-1">
            <label className="text-xs" style={{ display: 'block' }}>
              Label
              <input
                aria-label="Relationship label"
                style={fieldStyle}
                value={rel.label}
                onChange={(e) => updateRel(idx, 'label', e.target.value)}
              />
            </label>
            <label className="text-xs" style={{ display: 'block' }}>
              Character references (IDs, comma-separated)
              <input
                aria-label="Relationship character IDs"
                style={fieldStyle}
                value={rel.character_ids.join(', ')}
                onChange={(e) => updateRelCharIds(idx, e.target.value)}
              />
            </label>
            <label className="text-xs" style={{ display: 'block' }}>
              Dynamic
              <input
                aria-label="Relationship dynamic"
                style={fieldStyle}
                value={rel.dynamic}
                onChange={(e) => updateRel(idx, 'dynamic', e.target.value)}
              />
            </label>
            <label className="text-xs" style={{ display: 'block' }}>
              Public face
              <input
                aria-label="Relationship public face"
                style={fieldStyle}
                value={rel.public_face}
                onChange={(e) => updateRel(idx, 'public_face', e.target.value)}
              />
            </label>
            <label className="text-xs" style={{ display: 'block' }}>
              Hidden tension
              <input
                aria-label="Relationship hidden tension"
                style={fieldStyle}
                value={rel.hidden_tension}
                onChange={(e) => updateRel(idx, 'hidden_tension', e.target.value)}
              />
            </label>
            <label className="text-xs" style={{ display: 'block' }}>
              Constraints (one per line)
              <textarea
                aria-label="Relationship constraints"
                style={{ ...fieldStyle, minHeight: 40 }}
                value={arrayToLines(rel.constraints)}
                onChange={(e) => updateRelConstraints(idx, e.target.value)}
              />
            </label>
          </div>
        </div>
      ))}

      <button
        type="button"
        className="btn btn-secondary btn-sm"
        data-testid="relationship-editor-add-relationship"
        onClick={addRelationship}
        style={{ alignSelf: 'flex-start' }}
      >
        + Add relationship
      </button>
    </div>
  );
}
