import { useState } from 'react';
import { Link } from 'react-router-dom';
import type { GoldenPathSpecSummary } from '../../types/api';

interface SpecReviewStepProps {
  runId: string;
  specSummary: GoldenPathSpecSummary;
  specId: string | null | undefined;
  isSubmitting: boolean;
  onLockAndContinue: () => void;
}

export function SpecReviewStep({
  runId,
  specSummary,
  specId,
  isSubmitting,
  onLockAndContinue,
}: SpecReviewStepProps) {
  const isValid = specSummary.valid;
  const [reviewApproved, setReviewApproved] = useState(false);
  const canLock = isValid && reviewApproved && !isSubmitting;

  return (
    <div className="gp-spec-review">
      <div className="gp-spec-review-header">
        <h2 className="gp-spec-review-title">Review Novel Specification</h2>
        <p className="gp-spec-review-subtitle">
          The system has generated a complete Novel Spec from your greenlit concept.
          Review it below, then lock it to proceed with planning and drafting.
          <strong> No drafting occurs until you lock this spec.</strong>
        </p>
        <p className="gp-spec-review-run-id">
          Run ID: <code>{runId}</code>
        </p>
      </div>

      {/* Validation status */}
      <div className="gp-spec-review-status">
        <span className={`gp-status-badge ${isValid ? 'gp-status-badge--success' : 'gp-status-badge--error'}`}>
          {isValid ? '✅ Spec Valid' : '❌ Validation Failed'}
        </span>
        <span className="gp-status-badge gp-status-badge--info">
          🔓 {specSummary.lock_status === 'locked' ? 'Locked' : 'Unlocked — awaiting your review'}
        </span>
      </div>

      {/* Validation issues */}
      {specSummary.issues.length > 0 && (
        <div className="gp-spec-review-issues">
          <h3>⚠️ Validation Issues</h3>
          <ul>
            {specSummary.issues.map((issue) => (
              <li key={issue}>{issue}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Spec summary cards */}
      <div className="gp-spec-review-grid">
        {/* Commercial positioning */}
        <div className="gp-spec-review-card">
          <h3 className="gp-spec-review-card-title">📖 Commercial Positioning</h3>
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

        {/* Story architecture */}
        <div className="gp-spec-review-card">
          <h3 className="gp-spec-review-card-title">🏗️ Story Architecture</h3>
          <dl className="gp-spec-review-dl">
            <div>
              <dt>Beat Model</dt>
              <dd>{specSummary.beat_model ?? '—'}</dd>
            </div>
            <div>
              <dt>Theme</dt>
              <dd>{specSummary.theme ?? '—'}</dd>
            </div>
          </dl>
        </div>

        {/* Chapter plan */}
        <div className="gp-spec-review-card">
          <h3 className="gp-spec-review-card-title">📋 Chapter Plan</h3>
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
          <h3 className="gp-spec-review-card-title">👥 Characters</h3>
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

      {/* Link to full spec editor */}
      {specId && (
        <div className="gp-spec-review-editor-link">
          <Link
            to={`/editor/${encodeURIComponent(specId)}?workflow=spec-review`}
            className="btn btn-secondary"
          >
            📝 Open Full Spec Editor
          </Link>
          <span className="gp-spec-review-editor-hint">
            You can make detailed edits before locking.
          </span>
        </div>
      )}

      {/* Spec review approval gate */}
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
            I have reviewed this specification and approve it for locking.
            Once locked, the spec becomes immutable for all downstream stages.
          </span>
        </label>
      </div>

      {/* Lock and continue */}
      <div className="gp-spec-review-actions">
        <button
          className="btn btn-primary gp-spec-review-lock-btn"
          disabled={!canLock}
          onClick={onLockAndContinue}
        >
          {isSubmitting ? '🔄 Locking & Running Pipeline…' : '🔒 Lock Spec & Continue'}
        </button>
        {!isValid && (
          <p className="gp-spec-review-lock-hint">
            The spec must pass validation before it can be locked.
          </p>
        )}
        {isValid && !reviewApproved && (
          <p className="gp-spec-review-lock-hint">
            You must confirm your review above before locking.
          </p>
        )}
      </div>

      {/* Explainer */}
      <div className="gp-spec-review-explainer">
        <h3>What happens when you lock?</h3>
        <ol>
          <li><strong>Spec Lock</strong> — The specification becomes immutable for downstream stages</li>
          <li><strong>Planning</strong> — Chapter outlines and beat sheets are derived from the locked spec</li>
          <li><strong>Drafting</strong> — Full chapter drafts are generated</li>
          <li><strong>Continuity Check</strong> — Facts, timeline, and threads are verified</li>
          <li><strong>QA Evaluation</strong> — Objective quality checks run against the draft</li>
          <li><strong>Revision</strong> — Automated fixes for any QA issues found</li>
          <li><strong>Export</strong> — Your finished novel is packaged for download</li>
        </ol>
      </div>
    </div>
  );
}
