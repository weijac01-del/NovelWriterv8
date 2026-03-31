import { useState } from 'react';
import { Link } from 'react-router-dom';
import type { GoldenPathSpecSummary } from '../../types/api';
import { buildProjectPath } from '../../utils/projectRoutes';

interface SpecReviewStepProps {
  runId: string;
  specSummary: GoldenPathSpecSummary;
  specId: string | null | undefined;
  projectId?: string | null;
  isSubmitting: boolean;
  onLockAndContinue: () => void;
}

export function SpecReviewStep({
  runId,
  specSummary,
  specId,
  projectId,
  isSubmitting,
  onLockAndContinue,
}: SpecReviewStepProps) {
  const isValid = specSummary.valid;
  const [reviewApproved, setReviewApproved] = useState(false);
  const canLock = isValid && reviewApproved && !isSubmitting;
  const workflowModeLabel =
    {
      hybrid: 'Hybrid',
      quick_draft: 'Quick Draft',
      heavy_outliner: 'Heavy Outliner',
      discovery: 'Discovery',
      series: 'Series',
    }[specSummary.workflow_mode ?? 'hybrid'] ?? 'Hybrid';
  const workflowModeNote =
    specSummary.workflow_mode === 'quick_draft'
      ? 'Quick Draft keeps the strongest lock posture for the current MVP path; upstream changes require explicit reconcile.'
      : specSummary.workflow_mode === 'heavy_outliner'
        ? 'Heavy Outliner keeps the governing Blueprint explicit while expecting a denser planning stack before drafting.'
        : specSummary.workflow_mode === 'discovery'
          ? 'Discovery keeps Blueprint governance explicit while allowing more structure to emerge through drafting and later reconcile.'
          : specSummary.workflow_mode === 'series'
            ? 'Series mode keeps Blueprint governance explicit while carrying stronger continuity and canon obligations across linked documents.'
            : 'Hybrid mode keeps Blueprint governance explicit while allowing impact-aware upstream edits.';

  return (
    <div className="gp-spec-review">
      {/* Pre-Draft Review Banner */}
      <div className="gp-spec-review-header">
        <span className="gp-status-badge gp-status-badge--info" style={{ marginBottom: '0.5rem', display: 'inline-block' }}>
          Pre-Draft Review Checkpoint
        </span>
        <h2 className="gp-spec-review-title">Review Novel Blueprint</h2>
        <p className="gp-spec-review-subtitle">
          The system has generated a complete Novel Blueprint from your chosen concept.
          This is a <strong>required pre-draft checkpoint</strong>. Review the structure, characters, and arc below.
          Nothing will be drafted until you approve and lock this Blueprint.
        </p>
        <p className="gp-spec-review-run-id">
          Workflow ID: <code>{runId}</code>
        </p>
      </div>

      {/* ── Panel 1: Blueprint Readiness / State ── */}
      <div className="gp-spec-review-panel gp-spec-review-panel--status">
        <div className="gp-spec-review-status">
          <span className={`gp-status-badge ${isValid ? 'gp-status-badge--success' : 'gp-status-badge--error'}`}>
            {isValid ? '✅ Blueprint Ready' : '❌ Blueprint Needs Changes'}
          </span>
          <span className="gp-status-badge gp-status-badge--info">
            🔓 {specSummary.lock_status === 'locked' ? 'Locked' : 'Awaiting your approval'}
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

        {/* Lock consequence explainer — near the top where it matters */}
        <div className="gp-spec-review-explainer">
          <h3>What happens when you lock the blueprint?</h3>
          <ol>
            <li><strong>Blueprint Lock</strong> — The blueprint becomes the governing baseline for downstream work</li>
            <li><strong>Planning Board</strong> — Chapter outlines and beat sheets are derived from the locked blueprint</li>
            <li><strong>Manuscript Draft</strong> — Full chapter drafts are generated</li>
            <li><strong>Continuity Check</strong> — Facts, timeline, and threads are verified</li>
            <li><strong>Editorial Assessment</strong> — Editorial review checks run against the draft</li>
            <li><strong>Revision Plan</strong> — A revision plan is prepared for any editorial issues flagged</li>
            <li><strong>Export Package</strong> — Your finished project files are assembled for download</li>
          </ol>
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
                <dt>Genre</dt>
                <dd>{specSummary.genre ?? '—'}</dd>
              </div>
              <div>
                <dt>Audience</dt>
                <dd>{specSummary.audience ?? '—'}</dd>
              </div>
              <div>
                <dt>Promise</dt>
                <dd>{specSummary.promise ?? '—'}</dd>
              </div>
            </dl>
          </div>

          {/* Story structure */}
          <div className="gp-spec-review-card">
            <h3 className="gp-spec-review-card-title">🏗️ Story Structure</h3>
            <dl className="gp-spec-review-dl">
              <div>
                <dt>Story Structure Framework</dt>
                <dd>{specSummary.beat_model ?? '—'}</dd>
              </div>
              <div>
                <dt>Theme</dt>
                <dd>{specSummary.theme ?? '—'}</dd>
              </div>
            </dl>
          </div>

          {/* Chapter outline */}
          <div className="gp-spec-review-card">
            <h3 className="gp-spec-review-card-title">📋 Chapter Outline</h3>
            <dl className="gp-spec-review-dl">
              <div>
                <dt>Chapters</dt>
                <dd>{specSummary.chapter_count ?? '—'}</dd>
              </div>
              <div>
                <dt>Target Words</dt>
                <dd>{specSummary.target_word_count?.toLocaleString() ?? '—'}</dd>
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

      {/* ── Panel 3: Editor Action ── */}
      {specId && (
        <div className="gp-spec-review-panel gp-spec-review-panel--editor">
          <h3 className="gp-spec-review-panel-title">Edit Blueprint</h3>
          <p className="gp-spec-review-panel-desc">
            You can make detailed edits before locking the blueprint.
          </p>
          <Link
            to={buildProjectPath(`/editor/${encodeURIComponent(specId)}`, projectId, { workflow: 'spec-review' })}
            className="btn btn-secondary"
          >
            📝 Open Full Blueprint Editor
          </Link>
        </div>
      )}

      {/* ── Panel 4: Approval Gate ── */}
      <div className="gp-spec-review-panel gp-spec-review-panel--approval">
        <h3 className="gp-spec-review-panel-title">Blueprint Approval</h3>
        <p className="gp-spec-review-panel-desc">
          Locking this Blueprint will establish the governing baseline for all downstream work.
          Planning, drafting, continuity checks, and editorial review will all be governed by what you approve here.
        </p>
        <div className="gp-spec-review-approval">
          <label className="gp-spec-review-approval-label">
            <input
              type="checkbox"
              checked={reviewApproved}
              onChange={(e) => setReviewApproved(e.target.checked)}
              className="gp-spec-review-approval-checkbox"
              data-testid="spec-review-approval-checkbox"
            />
            <span>
              I have reviewed this blueprint and approve it for locking.
              Once locked, it becomes the governing blueprint for planning, drafting, continuity, and Editorial Review.
            </span>
          </label>
        </div>
      </div>

      {/* ── Panel 5: Lock Action ── */}
      <div className="gp-spec-review-panel gp-spec-review-panel--lock">
        <div className="gp-spec-review-actions">
          <button
            className="btn btn-primary gp-spec-review-lock-btn"
            disabled={!canLock}
            onClick={onLockAndContinue}
          >
            {isSubmitting ? '🔄 Locking & Running Workflow…' : '🔒 Lock Blueprint & Continue'}
          </button>
          {!isValid && (
            <p className="gp-spec-review-lock-hint">
              The blueprint must pass the readiness check before it can be locked.
            </p>
          )}
          {isValid && !reviewApproved && (
            <p className="gp-spec-review-lock-hint">
              You must confirm your review above before locking.
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
