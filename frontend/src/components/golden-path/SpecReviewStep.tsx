import { Link } from 'react-router-dom';
import type { GoldenPathSpecSummary } from '../../types/api';
import { formatWorkflowMode, formatWorkflowModeNote } from '../../utils/displayLabels';
import { buildProjectPath } from '../../utils/projectRoutes';

interface SpecReviewStepProps {
  runId: string;
  specSummary: GoldenPathSpecSummary;
  specId: string | null | undefined;
  projectId?: string | null;
  isSubmitting: boolean;
  onLockAndContinue: () => void;
}

function healthLevel(isValid: boolean, issueCount: number): 'green' | 'amber' | 'red' {
  if (!isValid) return 'red';
  if (issueCount > 0) return 'amber';
  return 'green';
}

const HEALTH_LABELS: Record<'green' | 'amber' | 'red', string> = {
  green: '✅ Blueprint Ready',
  amber: '⚠️ Minor Issues — Review Recommended',
  red: '❌ Blueprint Needs Changes',
};

export function SpecReviewStep({
  runId: _runId,
  specSummary,
  specId,
  projectId,
  isSubmitting,
  onLockAndContinue,
}: SpecReviewStepProps) {
  const isValid = specSummary.valid;
  const health = healthLevel(isValid, specSummary.issues.length);
  const canLock = isValid && !isSubmitting;
  const workflowModeLabel = formatWorkflowMode(specSummary.workflow_mode ?? 'hybrid');
  const workflowModeNote = formatWorkflowModeNote(specSummary.workflow_mode, specSummary.default_mode);

  return (
    <div className="gp-spec-review">
      {/* Confidence-building header */}
      <div className="gp-spec-review-header">
        <h2 className="gp-spec-review-title">Your Novel Blueprint is Ready</h2>
        <p className="gp-spec-review-subtitle">
          Review the key details below, then lock the Blueprint to start drafting.
          Once locked, it becomes the governing baseline for all downstream work — but you can always unlock and revise later.
        </p>
      </div>

      {/* ── Blueprint Health Indicator ── */}
      <div className="gp-spec-review-panel gp-spec-review-panel--status">
        <div className="gp-spec-review-status">
          <span className={`health-indicator health-indicator--${health}`}>
            {HEALTH_LABELS[health]}
          </span>
          <span className="gp-status-badge gp-status-badge--info">
            🧭 Mode: {workflowModeLabel}
          </span>
        </div>
        <p className="text-sm text-muted">
          {workflowModeNote}
        </p>

        {/* Readiness issues */}
        {specSummary.issues.length > 0 && (
          <div className="gp-spec-review-issues">
            <h3>⚠️ Readiness Issues</h3>
            <ul>
              {specSummary.issues.map((issue) => (
                <li key={issue}>{issue}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Lock consequence explainer — truthful per 06_UI §10 */}
        <div className="gp-spec-review-explainer">
          <h3>What happens when you lock the Blueprint?</h3>
          <ol>
            <li><strong>Governing Baseline</strong> — The Blueprint becomes the governing baseline for downstream work</li>
            <li><strong>Planning Board</strong> — Chapter outlines and beat sheets are derived from the locked Blueprint</li>
            <li><strong>Manuscript Draft</strong> — Full chapter drafts are generated</li>
            <li><strong>Continuity Check</strong> — Facts, timeline, and threads are verified</li>
            <li><strong>Editorial Assessment</strong> — Editorial Review checks run against the draft</li>
            <li><strong>Revision Plan</strong> — A Revision Plan is prepared for any editorial issues flagged</li>
            <li><strong>Export Package</strong> — Your finished project files are assembled for download</li>
          </ol>
          <p className="text-xs text-muted" style={{ marginTop: 'var(--space-2)' }}>
            Locking does not mean &quot;no changes after this point.&quot; You can unlock and revise later — changes may require reconciliation with downstream documents.
          </p>
        </div>
      </div>

      {/* ── Panel 2: Summary Cards ── */}
      <div className="gp-spec-review-panel">
        <h3 className="gp-spec-review-panel-title">Blueprint Summary</h3>
        <p className="gp-spec-review-panel-desc">
          Confirm the story structure, cast, chapter outline, and style guide before locking.
        </p>
        <div className="gp-spec-review-grid">
          {/* Market positioning */}
          <div className="gp-spec-review-card">
            <h3 className="gp-spec-review-card-title">📖 Market Positioning</h3>
            <dl className="gp-spec-review-dl">
              <div>
                <dt className="gp-spec-review-dt">Genre</dt>
                <dd className="gp-spec-review-dd">{specSummary.genre ?? '—'}</dd>
              </div>
              <div>
                <dt className="gp-spec-review-dt">Audience</dt>
                <dd className="gp-spec-review-dd">{specSummary.audience ?? '—'}</dd>
              </div>
              <div>
                <dt className="gp-spec-review-dt">Promise</dt>
                <dd className="gp-spec-review-dd">{specSummary.promise ?? '—'}</dd>
              </div>
            </dl>
          </div>

          {/* Story structure */}
          <div className="gp-spec-review-card">
            <h3 className="gp-spec-review-card-title">🏗️ Story Structure</h3>
            <dl className="gp-spec-review-dl">
              <div>
                <dt className="gp-spec-review-dt">Story Structure Framework</dt>
                <dd className="gp-spec-review-dd">{specSummary.beat_model ?? '—'}</dd>
              </div>
              <div>
                <dt className="gp-spec-review-dt">Theme</dt>
                <dd className="gp-spec-review-dd">{specSummary.theme ?? '—'}</dd>
              </div>
            </dl>
          </div>

          {/* Chapter outline */}
          <div className="gp-spec-review-card">
            <h3 className="gp-spec-review-card-title">📋 Chapter Outline</h3>
            <dl className="gp-spec-review-dl">
              <div>
                <dt className="gp-spec-review-dt">Chapters</dt>
                <dd className="gp-spec-review-dd">{specSummary.chapter_count ?? '—'}</dd>
              </div>
              <div>
                <dt className="gp-spec-review-dt">Target Words</dt>
                <dd className="gp-spec-review-dd">{specSummary.target_word_count?.toLocaleString() ?? '—'}</dd>
              </div>
            </dl>
          </div>

          {/* Setting */}
          <div className="gp-spec-review-card">
            <h3 className="gp-spec-review-card-title">🌍 Setting</h3>
            <p className="gp-spec-review-setting">
              {specSummary.setting ?? 'No setting overview available.'}
            </p>
          </div>

          {/* Characters */}
          <div className="gp-spec-review-card gp-spec-review-card--wide">
            <h3 className="gp-spec-review-card-title">👥 Cast</h3>
            {specSummary.characters.length > 0 ? (
              <div className="gp-spec-review-characters">
                {specSummary.characters.map((char) => (
                  <div key={char.name} className="gp-spec-review-character">
                    <strong>{char.name}</strong>
                    <span className="gp-spec-review-character-role">{char.role}</span>
                    {char.arc && <span className="gp-spec-review-character-arc">{char.arc}</span>}
                  </div>
                ))}
              </div>
            ) : (
              <p className="gp-result-empty">No characters defined yet</p>
            )}
          </div>
        </div>
      </div>

      {/* ── Editor Action ── */}
      {specId && (
        <div className="gp-spec-review-panel gp-spec-review-panel--editor">
          <Link
            to={buildProjectPath(`/editor/${encodeURIComponent(specId)}`, projectId, { workflow: 'spec-review' })}
            className="btn btn-secondary"
          >
            📝 I want to edit the Blueprint first
          </Link>
        </div>
      )}

      {/* ── Lock Action — simplified, no checkbox gate ── */}
      <div className="gp-spec-review-panel gp-spec-review-panel--lock">
        <div className="gp-spec-review-actions">
          <button
            className="btn btn-primary gp-spec-review-lock-btn"
            disabled={!canLock}
            onClick={onLockAndContinue}
          >
            {isSubmitting ? '🔄 Locking & Running Workflow…' : '✨ Looks Good — Start Drafting'}
          </button>
          {!isValid && (
            <p className="gp-spec-review-lock-hint">
              The Blueprint must pass the Readiness Check before it can be locked.
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
