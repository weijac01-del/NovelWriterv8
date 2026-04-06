import { useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { getArtifacts, getArtifactDetail } from '../api/client';
import { Badge } from '../components/shared/Badge';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import ModeIndicator from '../components/shared/ModeIndicator';
import ModeAwareGuidance from '../components/shared/ModeAwareGuidance';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { useProjectHandoffState } from '../hooks/useProjectHandoffState';
import { buildProjectPath } from '../utils/projectRoutes';
import { formatArtifactType, formatLockStatus } from '../utils/displayLabels';
import type { ArtifactSummary } from '../types/api';

/** Template definitions for planning documents surfaced on the Blueprint page. */
const PLANNING_DOC_TEMPLATES = [
  { type: 'character_summary', label: 'Character Summary', description: 'Key characters, arcs, and relationships' },
  { type: 'beat_sheet', label: 'Beat Sheet', description: 'Major story beats and turning points' },
  { type: 'chapter_outline', label: 'Chapter Outline', description: 'Chapter-by-chapter structural plan' },
  { type: 'world_notes', label: 'World Notes', description: 'World-building and setting details' },
  { type: 'theme_statement', label: 'Theme Statement', description: 'Core themes and narrative threads' },
  { type: 'scene_cards', label: 'Scene Cards', description: 'Individual scene breakdowns' },
] as const;

/** Planning / structural document types that live under the Blueprint umbrella. */
const BLUEPRINT_ARTIFACT_TYPES = new Set([
  'novel_spec',
  'beat_sheet',
  'character_summary',
  'chapter_outline',
  'world_notes',
  'theme_statement',
  'scene_cards',
]);

function artifactIsBlueprint(a: ArtifactSummary): boolean {
  return BLUEPRINT_ARTIFACT_TYPES.has(a.type);
}

/* ------------------------------------------------------------------ */
/*  Design-field extraction helpers                                    */
/* ------------------------------------------------------------------ */

/** Artifact structural keys that are not design content. */
const STRUCTURAL_KEYS = new Set([
  'metadata', 'revision_id', 'parent_revision', 'revision_history',
  'updated_by', 'updated_at', 'lock_status', 'mode_metadata',
  'governance', 'dependencies',
]);

/** Human-readable labels for recognized design fields. */
const DESIGN_FIELD_LABELS: Record<string, string> = {
  title: 'Title',
  genre: 'Genre',
  subgenre: 'Subgenre',
  premise: 'Premise',
  concept: 'Concept',
  logline: 'Logline',
  synopsis: 'Synopsis',
  structure_model: 'Structure Model',
  structure: 'Structure',
  framework: 'Framework',
  chapter_count: 'Target Chapters',
  target_chapters: 'Target Chapters',
  target_chapter_count: 'Target Chapters',
  num_chapters: 'Target Chapters',
  word_count: 'Target Word Count',
  word_count_target: 'Target Word Count',
  target_word_count: 'Target Word Count',
  themes: 'Themes',
  theme: 'Theme',
  setting: 'Setting',
  protagonist: 'Protagonist',
  characters: 'Characters',
  tone: 'Tone',
  point_of_view: 'Point of View',
  pov: 'Point of View',
  audience: 'Audience',
  target_audience: 'Target Audience',
  style: 'Style',
  narrative_style: 'Narrative Style',
  conflict: 'Central Conflict',
  central_conflict: 'Central Conflict',
};

/** Display order for recognized design fields. */
const FIELD_PRIORITY: string[] = [
  'title', 'genre', 'subgenre',
  'structure_model', 'structure', 'framework',
  'chapter_count', 'target_chapters', 'target_chapter_count', 'num_chapters',
  'word_count', 'word_count_target', 'target_word_count',
  'tone', 'style', 'narrative_style',
  'point_of_view', 'pov',
  'audience', 'target_audience',
  'themes', 'theme',
  'setting',
  'protagonist', 'characters',
  'conflict', 'central_conflict',
  'premise', 'concept', 'logline', 'synopsis',
];

interface DesignField {
  key: string;
  label: string;
  value: string;
  isLong: boolean;
}

function formatFieldValue(value: unknown): string | null {
  if (value == null || value === '') return null;
  if (typeof value === 'string') return value;
  if (typeof value === 'number') return value.toLocaleString();
  if (typeof value === 'boolean') return value ? 'Yes' : 'No';
  if (Array.isArray(value)) {
    if (value.length === 0) return null;
    return value.map((v) => (typeof v === 'string' ? v : JSON.stringify(v))).join(', ');
  }
  if (typeof value === 'object') return null;
  return String(value);
}

/** Extract human-readable design fields from a spec artifact payload. */
function extractDesignFields(artifact: Record<string, unknown>): DesignField[] {
  const fields: DesignField[] = [];
  const seen = new Set<string>();

  const processObj = (obj: Record<string, unknown>) => {
    for (const key of FIELD_PRIORITY) {
      if (seen.has(key)) continue;
      const formatted = formatFieldValue(obj[key]);
      if (formatted) {
        seen.add(key);
        fields.push({
          key,
          label:
            DESIGN_FIELD_LABELS[key] ??
            key.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase()),
          value: formatted,
          isLong: formatted.length > 80,
        });
      }
    }

    for (const [key, val] of Object.entries(obj)) {
      if (seen.has(key) || STRUCTURAL_KEYS.has(key)) continue;
      const formatted = formatFieldValue(val);
      if (formatted) {
        seen.add(key);
        fields.push({
          key,
          label:
            DESIGN_FIELD_LABELS[key] ??
            key.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase()),
          value: formatted,
          isLong: formatted.length > 80,
        });
      }
    }
  };

  processObj(artifact);

  for (const containerKey of ['novel_spec', 'spec', 'blueprint', 'design']) {
    const nested = artifact[containerKey];
    if (nested && typeof nested === 'object' && !Array.isArray(nested)) {
      processObj(nested as Record<string, unknown>);
    }
  }

  return fields;
}

/* ------------------------------------------------------------------ */
/*  Page component                                                     */
/* ------------------------------------------------------------------ */

export function BlueprintPage() {
  const {
    currentProjectId,
    currentProjectTitle,
    requestedProjectId,
    resolution,
    hasProject,
  } = useResolvedProject();

  const { handoff, isExportReady } = useProjectHandoffState(currentProjectId);

  const artifactsQuery = useQuery({
    queryKey: ['blueprint-artifacts', currentProjectId],
    queryFn: () => getArtifacts(currentProjectId ? { project_id: currentProjectId } : undefined),
    enabled: hasProject,
  });

  const specArtifact = useMemo(() => {
    return (artifactsQuery.data?.artifacts ?? []).find((a) => a.type === 'novel_spec') ?? null;
  }, [artifactsQuery.data?.artifacts]);

  const planningDocs = useMemo(() => {
    return (artifactsQuery.data?.artifacts ?? []).filter(
      (a) => artifactIsBlueprint(a) && a.type !== 'novel_spec',
    );
  }, [artifactsQuery.data?.artifacts]);

  // Group planning docs by type, preserving all artifacts (not just one per type).
  const planningDocsByType = useMemo(() => {
    const map = new Map<string, ArtifactSummary[]>();
    planningDocs.forEach((doc) => {
      const group = map.get(doc.type) ?? [];
      group.push(doc);
      map.set(doc.type, group);
    });
    // Sort each group by updated_at descending so the most recent appears first.
    for (const group of map.values()) {
      group.sort((a, b) => (b.updated_at ?? '').localeCompare(a.updated_at ?? ''));
    }
    return map;
  }, [planningDocs]);

  const specDetailQuery = useQuery({
    queryKey: ['blueprint-spec-detail', specArtifact?.artifact_id],
    queryFn: () => getArtifactDetail(specArtifact!.artifact_id),
    enabled: !!specArtifact,
  });

  const designFields = useMemo(() => {
    const artifact = specDetailQuery.data?.artifact;
    if (!artifact) return [];
    return extractDesignFields(artifact as unknown as Record<string, unknown>);
  }, [specDetailQuery.data?.artifact]);

  const compactFields = useMemo(() => designFields.filter((f) => !f.isLong), [designFields]);
  const expandedFields = useMemo(() => designFields.filter((f) => f.isLong), [designFields]);

  if (resolution === 'resolving') {
    return <LoadingSpinner message="Resolving project context…" />;
  }

  if (!hasProject) {
    return (
      <ProjectContextGate
        surfaceLabel="Blueprint"
        invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
      />
    );
  }

  if (artifactsQuery.isLoading) {
    return <LoadingSpinner message="Loading Blueprint…" />;
  }

  const specLocked = handoff?.spec_locked ?? false;

  return (
    <div>
      <div className="page-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Blueprint</h1>
            <ModeIndicator compact />
            <Badge
              label={specLocked ? 'Locked' : 'Unlocked'}
              variant={specLocked ? 'success' : 'warning'}
            />
          </div>
          <p className="page-subtitle">{currentProjectTitle ?? currentProjectId}</p>
          <p className="text-sm text-muted" style={{ marginTop: '0.375rem' }}>
            Your novel's conceptual design — structure, characters, and planning documents.
          </p>
        </div>
      </div>

      {/* Mode-aware guidance — shows mode-specific governance expectations */}
      <ModeAwareGuidance showGuidance showReadiness={!specLocked} draftingReady={handoff?.draft_ready ?? undefined} blockers={handoff?.draft_blockers ?? []} />

      {/* Book Design — governing spec with inline design content */}
      <div className="card mb-4" data-testid="blueprint-spec-card">
        <div className="card-header">
          <h3 className="card-title">Book Design</h3>
          <div className="flex gap-2 flex-wrap">
            <Badge label={formatLockStatus(specLocked ? 'locked' : 'unlocked')} variant={specLocked ? 'locked' : 'warning'} />
            {isExportReady && <Badge label="Export Ready" variant="success" />}
          </div>
        </div>
        <div className="card-body">
          {specArtifact ? (
            <>
              {/* Design content extracted from the spec artifact payload */}
              {specDetailQuery.isLoading ? (
                <div style={{ marginBottom: '0.75rem' }}>
                  <LoadingSpinner message="Loading design details…" />
                </div>
              ) : designFields.length > 0 ? (
                <>
                  {compactFields.length > 0 && (
                    <div className="grid-stats" style={{ marginBottom: '0.75rem' }}>
                      {compactFields.map((f) => (
                        <div key={f.key} className="card stat-card">
                          <div className="stat-card-label">{f.label}</div>
                          <div className="stat-card-value" style={{ fontSize: '0.95rem' }}>{f.value}</div>
                        </div>
                      ))}
                    </div>
                  )}
                  {expandedFields.length > 0 && (
                    <div style={{ marginBottom: '0.75rem' }}>
                      {expandedFields.map((f) => (
                        <div
                          key={f.key}
                          className="card"
                          style={{ padding: 'var(--space-4)', marginBottom: 'var(--space-3)' }}
                        >
                          <div className="stat-card-label" style={{ marginBottom: 'var(--space-2)' }}>{f.label}</div>
                          <div className="text-sm" style={{ lineHeight: 1.6, whiteSpace: 'pre-wrap' }}>{f.value}</div>
                        </div>
                      ))}
                    </div>
                  )}
                </>
              ) : !specDetailQuery.isError ? (
                <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
                  Design details will appear here once the Blueprint is populated.
                </p>
              ) : (
                <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
                  Could not load design details. Use the editor to view and edit the full Blueprint.
                </p>
              )}

              {/* Spec metadata */}
              <div className="grid-stats" style={{ marginBottom: '0.75rem' }}>
                <div className="card stat-card">
                  <div className="stat-card-label">Document</div>
                  <div className="stat-card-value" style={{ fontSize: '0.85rem' }}>{formatArtifactType(specArtifact.type)}</div>
                </div>
                <div className="card stat-card">
                  <div className="stat-card-label">Lock Status</div>
                  <div className="stat-card-value" style={{ fontSize: '0.85rem' }}>{formatLockStatus(specArtifact.lock_status ?? 'unknown')}</div>
                </div>
                <div className="card stat-card">
                  <div className="stat-card-label">Versions</div>
                  <div className="stat-card-value">{specArtifact.revision_count ?? 1}</div>
                </div>
              </div>

              {/* Actions */}
              <div className="flex gap-2 flex-wrap">
                <Link
                  to={buildProjectPath('/workstation', currentProjectId, { artifact_id: specArtifact.artifact_id })}
                  className="btn btn-primary btn-sm"
                >
                  Edit in Writing Studio
                </Link>
                <Link
                  to={buildProjectPath(`/artifacts/${encodeURIComponent(specArtifact.artifact_id)}`, currentProjectId)}
                  className="btn btn-secondary btn-sm"
                >
                  View Full Details
                </Link>
              </div>
            </>
          ) : (
            <EmptyState
              message="No Blueprint has been generated yet. Start a guided workflow to create your novel's governing Blueprint."
              action={{
                label: 'Start Guided Workflow',
                onClick: () => { window.location.href = buildProjectPath('/new-run', currentProjectId); },
              }}
            />
          )}
        </div>
      </div>

      {/* Planning Documents — template-backed work items */}
      <div className="card mb-4" data-testid="planning-docs-section">
        <div className="card-header">
          <h3 className="card-title">Planning Documents</h3>
          <span className="text-xs text-muted">Core planning documents for your novel</span>
        </div>
        <div className="card-body">
          <div style={{ display: 'grid', gap: 'var(--space-3)', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))' }}>
            {PLANNING_DOC_TEMPLATES.map((template) => {
              const docs = planningDocsByType.get(template.type) ?? [];
              if (docs.length > 0) {
                return docs.map((doc) => {
                  const isLocked = doc.lock_status === 'locked';
                  return (
                    <div key={doc.artifact_id} className="card" style={{ padding: 'var(--space-4)' }}>
                      <div className="flex items-center justify-between gap-2" style={{ marginBottom: 4 }}>
                        <strong className="text-sm">{formatArtifactType(doc.type)}</strong>
                        <Badge
                          label={isLocked ? 'Locked' : 'Draft'}
                          variant={isLocked ? 'success' : 'info'}
                        />
                      </div>
                      <p className="text-xs text-muted" style={{ marginBottom: 8 }}>
                        {doc.revision_count ?? 1} version{(doc.revision_count ?? 1) !== 1 ? 's' : ''}
                        {docs.length > 1 && (
                          <> · {doc.artifact_id.slice(0, 8)}</>
                        )}
                      </p>
                      <div className="flex gap-2">
                        <Link
                          to={buildProjectPath('/workstation', currentProjectId, { artifact_id: doc.artifact_id })}
                          className="btn btn-ghost btn-sm"
                        >
                          Edit in Writing Studio
                        </Link>
                        <Link
                          to={buildProjectPath(`/artifacts/${encodeURIComponent(doc.artifact_id)}`, currentProjectId)}
                          className="btn btn-ghost btn-sm"
                        >
                          View Details
                        </Link>
                      </div>
                    </div>
                  );
                });
              }
              return (
                <div
                  key={template.type}
                  className="card"
                  style={{
                    padding: 'var(--space-4)',
                    border: '1.5px dashed var(--color-border, #d0d0d0)',
                    opacity: 0.7,
                  }}
                >
                  <div className="flex items-center justify-between gap-2" style={{ marginBottom: 4 }}>
                    <strong className="text-sm">{template.label}</strong>
                    <Badge label="Not started" variant="neutral" />
                  </div>
                  <p className="text-xs text-muted" style={{ marginBottom: 8 }}>
                    {template.description}
                  </p>
                  <Link
                    to={buildProjectPath('/new-run', currentProjectId)}
                    className="btn btn-ghost btn-sm"
                  >
                    Initialize via Workflow
                  </Link>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
