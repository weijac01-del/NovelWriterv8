/**
 * BlueprintSectionModal
 *
 * Full-screen modal editor for a single Blueprint section.
 *
 * Product contract:
 * – Occupies essentially the full screen so the user feels they are editing
 *   a dedicated governed section of their Blueprint — not a tiny widget or
 *   a Writing Studio document.
 * – Clearly identifies the section by name and labels it "Blueprint Section".
 * – Has a clean Save / Cancel pattern.
 * – Supports scrolling inside the modal body.
 * – Does NOT route to Writing Studio, artifact detail pages, or guided
 *   workflow. The user stays in the Blueprint product context.
 */

import { useState, useCallback, useEffect, useMemo } from 'react';
import * as Dialog from '@radix-ui/react-dialog';
import type { ChildDocumentType } from '../../types/api';
import type { BlueprintSectionDef } from '../../config/blueprintSections';
import type { ChildDocEditorProps } from './MarketPositioningEditor';
import type { ArtifactFieldLocation, BookDesignFieldDef } from './BookDesignFields';

import {
  BOOK_DESIGN_EDIT_GROUPS,
  BOOK_DESIGN_FIELD_MAP,
  NUMERIC_DESIGN_FIELDS,
  findFieldMatch,
  getFieldLocations,
  cloneArtifactForSave,
  setFieldAtLocation,
  deleteFieldAtLocation,
  locationsMatch,
} from './BookDesignFields';
import { CHILD_DOCUMENT_LABELS } from '../../types/api';

import { CharacterDocumentEditor } from './CharacterDocumentEditor';
import { StoryStructureEditor } from './StoryStructureEditor';
import { ChapterOutlineEditor } from './ChapterOutlineEditor';
import { WorldSettingEditor } from './WorldSettingEditor';
import { MarketPositioningEditor } from './MarketPositioningEditor';
import { RevisionPlanEditor } from './RevisionPlanEditor';
import { BLUEPRINT_SECTION_ICONS } from '../../lib/icons/uiIcons';

// ---------------------------------------------------------------------------
// Styles
// ---------------------------------------------------------------------------

/**
 * Backdrop overlay: covers the entire viewport with a semi-transparent
 * background to suppress the underlying page and give the full-screen
 * section editor a dedicated, visually dominant workspace.
 */
const overlayStyle: React.CSSProperties = {
  position: 'fixed',
  inset: 0,
  zIndex: 1000,
  background: 'rgba(0,0,0,0.65)',
};

/**
 * The dialog fills the full viewport — this is intentional.
 * Blueprint Section editing is a dedicated governed workspace, not a popup.
 */
const dialogStyle: React.CSSProperties = {
  position: 'fixed',
  inset: 0,
  zIndex: 1001,
  width: '100%',
  height: '100%',
  maxWidth: 'none',
  background: 'var(--color-surface, #fff)',
  borderRadius: 0,
  boxShadow: 'none',
  display: 'flex',
  flexDirection: 'column',
  overflow: 'hidden',
};

const modalHeaderStyle: React.CSSProperties = {
  display: 'flex',
  alignItems: 'flex-start',
  justifyContent: 'space-between',
  padding: '1.25rem 1.5rem 1rem',
  borderBottom: '1px solid var(--color-border, #e5e7eb)',
  gap: '1rem',
  flexShrink: 0,
};

const modalBodyStyle: React.CSSProperties = {
  flex: 1,
  overflowY: 'auto',
  padding: '1.5rem',
  minHeight: 0,
};

const modalFooterStyle: React.CSSProperties = {
  display: 'flex',
  alignItems: 'center',
  gap: '0.75rem',
  padding: '1rem 1.5rem',
  borderTop: '1px solid var(--color-border, #e5e7eb)',
  flexShrink: 0,
};

const inputStyle: React.CSSProperties = {
  display: 'block',
  width: '100%',
  padding: '6px 10px',
  border: '1px solid var(--color-border, #d0d0d0)',
  borderRadius: 6,
  fontSize: '0.85rem',
  lineHeight: 1.5,
  background: 'var(--color-input-bg, #fafafa)',
};

// ---------------------------------------------------------------------------
// Helpers — spec field draft
// ---------------------------------------------------------------------------

function buildSpecDraft(specDetail: Record<string, unknown> | undefined): {
  draft: Record<string, string>;
  originalKeys: Set<string>;
  originalLocations: Record<string, ArtifactFieldLocation | null>;
} {
  const draft: Record<string, string> = {};
  const originalKeys = new Set<string>();
  const originalLocations: Record<string, ArtifactFieldLocation | null> = {};

  for (const group of BOOK_DESIGN_EDIT_GROUPS) {
    for (const fieldDef of group.fields) {
      const match = specDetail ? findFieldMatch(specDetail, fieldDef) : null;
      const value = match?.value ?? '';
      draft[fieldDef.key] = value;
      originalLocations[fieldDef.key] = match ? { containerKey: match.containerKey, key: match.key } : null;
      if (value !== '') originalKeys.add(fieldDef.key);
    }
  }

  return { draft, originalKeys, originalLocations };
}

/** Compute the merged artifact payload ready for saveArtifact(). */
function computeSpecPayload(
  specDetail: Record<string, unknown>,
  draft: Record<string, string>,
  originalKeys: Set<string>,
  originalLocations: Record<string, ArtifactFieldLocation | null>,
): Record<string, unknown> {
  const payload = cloneArtifactForSave(specDetail);

  for (const [key, value] of Object.entries(draft)) {
    const fieldDef = BOOK_DESIGN_FIELD_MAP.get(key);
    if (!fieldDef) continue;
    const trimmed = typeof value === 'string' ? value.trim() : value;
    if (!trimmed && !originalKeys.has(key)) continue;

    const numericValue = Number(value);
    const parsed =
      NUMERIC_DESIGN_FIELDS.has(key) && Number.isFinite(numericValue) && trimmed !== ''
        ? numericValue
        : value;

    const targetLocation = originalLocations[key] ?? { containerKey: null, key };
    setFieldAtLocation(payload, targetLocation, parsed);

    const fieldLocs = getFieldLocations(fieldDef);
    for (const location of fieldLocs) {
      if (locationsMatch(location, targetLocation)) continue;
      deleteFieldAtLocation(payload, location);
    }
  }

  return payload;
}

// ---------------------------------------------------------------------------
// Helpers — child-doc draft
// ---------------------------------------------------------------------------

function buildChildDocDraft(childDoc: Record<string, unknown> | undefined): Record<string, unknown> {
  if (!childDoc) return {};
  const payload = { ...(childDoc as Record<string, unknown>) };
  delete payload.metadata;
  delete payload.governance;
  delete payload.dependencies;
  delete payload.parent_blueprint_id;
  delete payload.document_type;
  return { ...payload };
}

function isRenderableValue(value: unknown): value is string | number | boolean {
  return ['string', 'number', 'boolean'].includes(typeof value);
}

function humanizeKey(key: string): string {
  return key
    .replaceAll('_', ' ')
    .replace(/\b\w/g, (char) => char.toUpperCase());
}

function flattenReadOnlyValue(value: unknown): string | null {
  if (isRenderableValue(value)) {
    const text = String(value).trim();
    return text.length ? text : null;
  }
  if (Array.isArray(value)) {
    const flattened = value
      .map((item) => flattenReadOnlyValue(item))
      .filter((item): item is string => Boolean(item));
    if (!flattened.length) return null;
    return flattened.slice(0, 3).join(' • ');
  }
  if (value && typeof value === 'object') {
    const parts = Object.entries(value as Record<string, unknown>)
      .map(([key, nestedValue]) => {
        const nested = flattenReadOnlyValue(nestedValue);
        if (!nested) return null;
        return `${humanizeKey(key)}: ${nested}`;
      })
      .filter((item): item is string => Boolean(item));
    if (!parts.length) return null;
    return parts.slice(0, 2).join(' • ');
  }
  return null;
}

function buildReadOnlyEntries(payload: Record<string, unknown>): Array<{ label: string; value: string }> {
  const entries: Array<{ label: string; value: string }> = [];
  Object.entries(payload).forEach(([key, value]) => {
    const flattened = flattenReadOnlyValue(value);
    if (!flattened) return;
    entries.push({ label: humanizeKey(key), value: flattened });
  });
  return entries;
}

// ---------------------------------------------------------------------------
// Props
// ---------------------------------------------------------------------------

export interface BlueprintSectionModalProps {
  section: BlueprintSectionDef;
  isOpen: boolean;
  isSaving: boolean;
  readOnly?: boolean;

  /** Spec artifact payload — used only for spec_fields sections. */
  specDetail: Record<string, unknown> | undefined;
  /** Called with the ready-to-save merged artifact payload. */
  onSaveSpecFields: (mergedPayload: Record<string, unknown>) => void;

  /** Child document data — used only for child_document sections. */
  childDoc: Record<string, unknown> | undefined;
  /** Called with the ready-to-save child-doc domain payload (no envelope). */
  onSaveChildDoc: (draft: Record<string, unknown>) => void;
  /** Called for composite sections that save spec fields and a child document together. */
  onSaveComposite?: (payload: {
    specPayload: Record<string, unknown>;
    childDocDraft: Record<string, unknown>;
  }) => void;

  legacyFallbackPreview?: string | null;
  onClose: () => void;
}

// ---------------------------------------------------------------------------
// Main component
// ---------------------------------------------------------------------------

export function BlueprintSectionModal({
  section,
  isOpen,
  isSaving,
  readOnly = false,
  specDetail,
  onSaveSpecFields,
  childDoc,
  onSaveChildDoc,
  onSaveComposite,
  legacyFallbackPreview = null,
  onClose,
}: BlueprintSectionModalProps) {
  const isSpecFields = section.persistence.type === 'spec_fields';
  const isComposite = section.persistence.type === 'composite';
  const sectionGroups = section.persistence.type === 'spec_fields'
    ? section.persistence.groups
    : section.persistence.type === 'composite'
      ? section.persistence.specGroups
      : undefined;

  // --- Spec-fields state ---
  const [specDraft, setSpecDraft] = useState<Record<string, string>>({});
  const [originalKeys, setOriginalKeys] = useState<Set<string>>(new Set());
  const [originalLocations, setOriginalLocations] = useState<
    Record<string, ArtifactFieldLocation | null>
  >({});

  // --- Child-doc state ---
  const [childDocDraft, setChildDocDraft] = useState<Record<string, unknown>>({});
  const [initialSpecDraft, setInitialSpecDraft] = useState<Record<string, string>>({});
  const [initialChildDocDraft, setInitialChildDocDraft] = useState<Record<string, unknown>>({});
  const SectionIcon = BLUEPRINT_SECTION_ICONS[section.icon];

  const normalizeValue = useCallback((value: unknown): unknown => {
    if (Array.isArray(value)) return value.map((item) => normalizeValue(item));
    if (value && typeof value === 'object') {
      const sortedEntries = Object.entries(value as Record<string, unknown>)
        .sort(([left], [right]) => left.localeCompare(right))
        .map(([key, nestedValue]) => [key, normalizeValue(nestedValue)] as const);
      return Object.fromEntries(sortedEntries);
    }
    return value;
  }, []);

  const isDirty = useMemo(() => {
    if (readOnly) return false;
    const specChanged = JSON.stringify(normalizeValue(specDraft)) !== JSON.stringify(normalizeValue(initialSpecDraft));
    const childChanged = JSON.stringify(normalizeValue(childDocDraft)) !== JSON.stringify(normalizeValue(initialChildDocDraft));
    return specChanged || childChanged;
  }, [childDocDraft, initialChildDocDraft, initialSpecDraft, normalizeValue, readOnly, specDraft]);

  // Hydrate draft when modal opens
  useEffect(() => {
    if (!isOpen) return;
    if (isSpecFields || isComposite) {
      const { draft, originalKeys: ok, originalLocations: ol } = buildSpecDraft(specDetail);
      setSpecDraft(draft);
      setInitialSpecDraft(draft);
      setOriginalKeys(ok);
      setOriginalLocations(ol);
    } else {
      setSpecDraft({});
      setInitialSpecDraft({});
    }
    if (!isSpecFields || isComposite) {
      const childDraft = buildChildDocDraft(childDoc);
      setChildDocDraft(childDraft);
      setInitialChildDocDraft(childDraft);
    } else {
      setChildDocDraft({});
      setInitialChildDocDraft({});
    }
    // Re-hydrate only when the section changes or the modal re-opens
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isOpen, section.key]);

  // --- Save handlers ---
  const handleSaveSpec = useCallback(() => {
    if (!specDetail) return;
    const payload = computeSpecPayload(specDetail, specDraft, originalKeys, originalLocations);
    onSaveSpecFields(payload);
  }, [specDetail, specDraft, originalKeys, originalLocations, onSaveSpecFields]);

  const handleChildDocChange = useCallback((field: string, value: unknown) => {
    if (readOnly) return;
    setChildDocDraft((prev) => ({ ...prev, [field]: value }));
  }, [readOnly]);

  const handleSaveChildDoc = useCallback(() => {
    onSaveChildDoc(childDocDraft);
  }, [childDocDraft, onSaveChildDoc]);

  const handleSaveComposite = useCallback(() => {
    if (!specDetail || !onSaveComposite) return;
    const specPayload = computeSpecPayload(specDetail, specDraft, originalKeys, originalLocations);
    onSaveComposite({ specPayload, childDocDraft });
  }, [
    childDocDraft,
    onSaveComposite,
    originalKeys,
    originalLocations,
    specDetail,
    specDraft,
  ]);

  const handleSave = isSpecFields
    ? handleSaveSpec
    : isComposite
      ? handleSaveComposite
      : handleSaveChildDoc;

  const requestClose = useCallback(() => {
    if (isSaving) return;
    if (isDirty) {
      const confirmed = window.confirm('Discard unsaved Blueprint section changes?');
      if (!confirmed) return;
    }
    onClose();
  }, [isDirty, isSaving, onClose]);

  return (
    <Dialog.Root open={isOpen} onOpenChange={(open) => { if (!open) requestClose(); }}>
      <Dialog.Portal>
        <Dialog.Overlay
          style={overlayStyle}
          data-testid="blueprint-section-modal-overlay"
        />
        <Dialog.Content
          style={dialogStyle}
          data-testid="blueprint-section-modal"
          onEscapeKeyDown={(event) => {
            event.preventDefault();
            requestClose();
          }}
          onPointerDownOutside={(event) => {
            event.preventDefault();
            requestClose();
          }}
          onInteractOutside={(event) => {
            event.preventDefault();
          }}
        >
          {/* ── Header ── */}
          <div style={modalHeaderStyle}>
            <div>
              <div style={{ fontSize: '0.72rem', fontWeight: 600, color: 'var(--color-text-muted)', marginBottom: 6 }}>
                Blueprint Section
              </div>
              <Dialog.Title asChild>
                <h2 style={{ margin: 0, fontSize: '1.25rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: 8 }}>
                  <span aria-hidden="true"><SectionIcon size={18} /></span>
                  {section.label}
                </h2>
              </Dialog.Title>
              <Dialog.Description asChild>
                <p style={{ margin: '4px 0 0', fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>
                  {section.description}
                </p>
              </Dialog.Description>
            </div>
            <Dialog.Close asChild>
              <button
                type="button"
                className="btn btn-ghost btn-sm"
                style={{ flexShrink: 0, marginTop: 2 }}
                aria-label="Close section"
                onClick={(event) => {
                  event.preventDefault();
                  requestClose();
                }}
              >
                ✕
              </button>
            </Dialog.Close>
          </div>

          {/* ── Body ── */}
          <div style={modalBodyStyle}>
            {readOnly ? (
              <div
                className="card"
                style={{
                  marginBottom: '1rem',
                  borderStyle: 'dashed',
                  background: 'var(--color-bg-secondary, #f8fafc)',
                }}
              >
                <div className="card-body" style={{ padding: '0.65rem 0.8rem' }}>
                  <p className="text-xs text-muted" style={{ margin: 0 }}>
                    Blueprint is locked. This section is open in read-only mode.
                  </p>
                </div>
              </div>
            ) : null}
            {!readOnly && legacyFallbackPreview ? (
              <div className="card" style={{ marginBottom: '1rem', borderStyle: 'dashed' }}>
                <div className="card-body" style={{ padding: '0.65rem 0.8rem' }}>
                  <p className="text-xs text-muted" style={{ margin: 0 }}>
                    This section currently relies on legacy fallback context. Save this section to replace fallback-only state with canonical section truth.
                  </p>
                </div>
              </div>
            ) : null}
            {readOnly ? (
              <ReadOnlySectionView
                section={section}
                specDraft={specDraft}
                childDocDraft={childDocDraft}
                groups={sectionGroups}
              />
            ) : isSpecFields ? (
              <SpecFieldsEditor
                specDraft={specDraft}
                setSpecDraft={setSpecDraft}
                groups={sectionGroups}
                inputStyle={inputStyle}
              />
            ) : isComposite ? (
              <div className="flex flex-col gap-6">
                <SpecFieldsEditor
                  specDraft={specDraft}
                  setSpecDraft={setSpecDraft}
                  groups={sectionGroups}
                  inputStyle={inputStyle}
                />
                <div>
                  <div
                    style={{
                      fontWeight: 700,
                      fontSize: '0.65rem',
                      textTransform: 'uppercase',
                      letterSpacing: '0.08em',
                      color: 'var(--color-text-muted)',
                      marginBottom: '0.75rem',
                    }}
                  >
                    Section-owned document details
                  </div>
                  <ChildDocEditorDispatch
                    childDocType={section.persistence.childDocType}
                    draft={childDocDraft}
                    onChange={handleChildDocChange}
                  />
                </div>
              </div>
            ) : (
              <ChildDocEditorDispatch
                childDocType={
                  (section.persistence as Extract<typeof section.persistence, { type: 'child_document' }>)
                    .childDocType
                }
                draft={childDocDraft}
                onChange={handleChildDocChange}
              />
            )}
          </div>

          {/* ── Footer ── */}
          <div style={modalFooterStyle}>
            {!readOnly ? (
              <button
                type="button"
                className="btn btn-primary"
                disabled={isSaving}
                data-testid={`blueprint-section-modal-save-${section.key}`}
                onClick={handleSave}
              >
                {isSaving ? 'Saving…' : 'Save Section'}
              </button>
            ) : null}
            <button
              type="button"
              className={readOnly ? 'btn btn-secondary' : 'btn btn-secondary'}
              disabled={isSaving}
              data-testid="blueprint-section-modal-cancel"
              onClick={requestClose}
            >
              {readOnly ? 'Done reviewing' : 'Cancel'}
            </button>
          </div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}

interface ReadOnlySectionViewProps {
  section: BlueprintSectionDef;
  specDraft: Record<string, string>;
  childDocDraft: Record<string, unknown>;
  groups?: readonly string[];
}

function ReadOnlySectionView({
  section,
  specDraft,
  childDocDraft,
  groups,
}: ReadOnlySectionViewProps) {
  const visibleGroups = BOOK_DESIGN_EDIT_GROUPS.filter((group) => !groups || groups.includes(group.label));
  const childDocLabel =
    section.persistence.type === 'child_document' || section.persistence.type === 'composite'
      ? CHILD_DOCUMENT_LABELS[section.persistence.childDocType] ?? 'Section details'
      : null;

  const childDocEntries = buildReadOnlyEntries(childDocDraft).slice(0, 12);
  const specFieldCount = visibleGroups.reduce((count, group) => (
    count + group.fields.filter((field) => (specDraft[field.key] ?? '').trim().length > 0).length
  ), 0);
  const hasAnyReadOnlyContent = specFieldCount > 0 || childDocEntries.length > 0;

  if (!hasAnyReadOnlyContent) {
    return (
      <div style={{ maxWidth: 760, margin: '0 auto' }}>
        <div className="card">
          <div className="card-body">
            <h3 style={{ marginTop: 0, marginBottom: 8, fontSize: '1rem' }}>{section.label}</h3>
            <p className="text-sm text-muted" style={{ marginBottom: 8 }}>
              No section guidance is recorded yet for this project.
            </p>
            <p className="text-sm text-muted" style={{ margin: 0 }}>
              This section will show your Blueprint decisions here once they are captured.
            </p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      {visibleGroups.length > 0 ? (
        <div className="card">
          <div className="card-body">
            {visibleGroups.map((group) => {
              const fields = group.fields
                .map((field) => ({ label: field.label, value: specDraft[field.key] ?? '' }))
                .filter((field) => field.value.trim().length > 0);
              if (!fields.length) return null;
              return (
                <div key={group.label} style={{ marginBottom: '1rem' }}>
                  <div className="text-xs text-muted" style={{ textTransform: 'uppercase', fontWeight: 700, marginBottom: 6 }}>
                    {group.label}
                  </div>
                  <div style={{ display: 'grid', gap: 6 }}>
                    {fields.map((field) => (
                      <div key={field.label}>
                        <div className="text-xs text-muted">{field.label}</div>
                        <div className="text-sm">{field.value}</div>
                      </div>
                    ))}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      ) : null}

      {childDocLabel ? (
        <div className="card">
          <div className="card-body">
            <div className="text-xs text-muted" style={{ textTransform: 'uppercase', fontWeight: 700, marginBottom: 6 }}>
              {childDocLabel}
            </div>
            {childDocEntries.length ? (
              <div style={{ display: 'grid', gap: 6 }}>
                {childDocEntries.map((entry) => (
                  <div key={entry.label}>
                    <div className="text-xs text-muted" style={{ textTransform: 'capitalize' }}>{entry.label}</div>
                    <div className="text-sm">{entry.value}</div>
                  </div>
                ))}
              </div>
            ) : null}
          </div>
        </div>
      ) : null}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Spec-fields editor (Book Design)
// ---------------------------------------------------------------------------

interface SpecFieldsEditorProps {
  specDraft: Record<string, string>;
  setSpecDraft: React.Dispatch<React.SetStateAction<Record<string, string>>>;
  groups?: readonly string[];
  inputStyle: React.CSSProperties;
}

function SpecFieldsEditor({
  specDraft,
  setSpecDraft,
  groups,
  inputStyle: is,
}: SpecFieldsEditorProps) {
  const visibleGroups = BOOK_DESIGN_EDIT_GROUPS.filter(
    (group) => !groups || groups.includes(group.label),
  );
  return (
    <div data-testid="blueprint-edit-form">
      {visibleGroups.map((group) => (
        <div
          key={group.label}
          data-testid={`book-design-group-${group.label.toLowerCase().replace(/[^a-z0-9]/g, '-')}`}
          style={{ marginBottom: '1.75rem' }}
        >
          <div
            style={{
              fontWeight: 700,
              fontSize: '0.65rem',
              textTransform: 'uppercase',
              letterSpacing: '0.08em',
              color: 'var(--color-text-muted)',
              marginBottom: '0.75rem',
            }}
          >
            {group.label}
          </div>
          <div
            style={{
              display: 'grid',
              gap: '0.85rem',
              gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))',
            }}
          >
            {group.fields.map((fieldDef: BookDesignFieldDef) => (
              <label key={fieldDef.key} style={{ display: 'block' }}>
                <div style={{ fontSize: '0.8rem', fontWeight: 600, marginBottom: '0.3rem' }}>
                  {fieldDef.label}
                </div>
                {fieldDef.inputType === 'textarea' ? (
                  <textarea
                    aria-label={fieldDef.label}
                    rows={3}
                    style={{ ...is, resize: 'vertical' }}
                    value={specDraft[fieldDef.key] ?? ''}
                    onChange={(e) =>
                      setSpecDraft((prev) => ({ ...prev, [fieldDef.key]: e.target.value }))
                    }
                  />
                ) : (
                  <input
                    aria-label={fieldDef.label}
                    type={fieldDef.inputType === 'number' ? 'number' : 'text'}
                    style={is}
                    value={specDraft[fieldDef.key] ?? ''}
                    onChange={(e) =>
                      setSpecDraft((prev) => ({ ...prev, [fieldDef.key]: e.target.value }))
                    }
                  />
                )}
              </label>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Child-doc editor dispatcher
// ---------------------------------------------------------------------------

interface ChildDocEditorDispatchProps {
  childDocType: ChildDocumentType;
  draft: Record<string, unknown>;
  onChange: ChildDocEditorProps['onChange'];
}

function ChildDocEditorDispatch({ childDocType, draft, onChange }: ChildDocEditorDispatchProps) {
  switch (childDocType) {
    case 'character_document':
      return <CharacterDocumentEditor draft={draft} onChange={onChange} />;
    case 'story_structure':
      return <StoryStructureEditor draft={draft} onChange={onChange} />;
    case 'chapter_outline_document':
      return <ChapterOutlineEditor draft={draft} onChange={onChange} />;
    case 'world_setting':
      return <WorldSettingEditor draft={draft} onChange={onChange} />;
    case 'market_positioning':
      return <MarketPositioningEditor draft={draft} onChange={onChange} />;
    case 'revision_plan':
      return <RevisionPlanEditor draft={draft} onChange={onChange} />;
    default:
      return (
        <p className="text-sm text-muted">No editor available for this section type.</p>
      );
  }
}
