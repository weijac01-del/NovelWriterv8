import { useState } from 'react';
import { Link } from 'react-router-dom';
import type { GoldenPathSpecSummary } from '../../types/api';
import { formatWorkflowMode, formatWorkflowModeNote } from '../../utils/displayLabels';
import { buildProjectPath } from '../../utils/projectRoutes';

interface SpecReviewStepProps {
  specSummary: GoldenPathSpecSummary;
  specId: string | null | undefined;
  projectId?: string | null;
  isSubmitting: boolean;
  onLockAndContinue: () => void;
  onReturnToBlueprint?: () => void;
}

const EMPTY_FIELD_VALUE = '—';
const EMPTY_PROMISE_VALUE =
  'Add a reader promise in Blueprint if you want to make the reader payoff explicit before locking.';
const EMPTY_SETTING_VALUE =
  'World and setting details will be populated once the Blueprint is fully generated.';

function normalizeReviewText(value: string | null | undefined): string | null {
  const trimmed = value?.trim();
  return trimmed ? trimmed : null;
}

export function SpecReviewStep({
  specSummary,
  specId,
  projectId,
  isSubmitting,
  onLockAndContinue,
  onReturnToBlueprint,
}: SpecReviewStepProps) {
  const isValid = specSummary.valid;
  const [reviewApproved, setReviewApproved] = useState(false);
  const canLock = isValid && reviewApproved && !isSubmitting;
  const workflowModeLabel = formatWorkflowMode(specSummary.workflow_mode ?? 'hybrid');
  const workflowModeNote = formatWorkflowModeNote(specSummary.workflow_mode, specSummary.default_mode);
  const lockStatusLabel = specSummary.lock_status === 'locked' ? 'Blueprint locked' : 'Ready to lock';
  const genre = normalizeReviewText(specSummary.genre);
  const audience = normalizeReviewText(specSummary.audience);
  const beatModel = normalizeReviewText(specSummary.beat_model);
  const theme = normalizeReviewText(specSummary.theme);
  const promise = normalizeReviewText(specSummary.promise);
  const setting = normalizeReviewText(specSummary.setting);

  return (
    <div className="gp-spec-review">

      {/* ── Zone 1: Checkpoint header ── */}
      <div className="gp-spec-review-header">
        <div className="gp-spec-review-state">
          <span className={`gp-spec-review-state-badge ${isValid ? 'gp-spec-review-state-badge--ready' : 'gp-spec-review-state-badge--issues'}`}>
            {isValid ? 'Blueprint ready to lock' : 'Blueprint needs changes'}
          </span>
        </div>
        <h2 className="gp-spec-review-title">Review Novel Blueprint</h2>
        <p className="gp-spec-review-subtitle">
          Review the core story choices below before locking your Blueprint and continuing to planning and drafting.
        </p>
        <div className="gp-spec-review-meta">
          <span className="gp-spec-review-meta-item">Mode: {workflowModeLabel}</span>
          <span className="gp-spec-review-meta-sep" aria-hidden="true">·</span>
          <span className="gp-spec-review-meta-item">{lockStatusLabel}</span>
        </div>
      </div>

      {/* Readiness issues — shown prominently when present */}
      {specSummary.issues.length > 0 && (
        <div className="gp-spec-review-issues">
          <p className="gp-spec-review-issues-heading">Readiness issues</p>
          <ul className="gp-spec-review-issues-list">
            {specSummary.issues.map((issue) => (
              <li key={issue}>{issue}</li>
            ))}
          </ul>
        </div>
      )}

      {/* ── Zone 2: Review content ── */}
      <div className="gp-spec-review-content">
        <div className="gp-spec-review-content-header">
          <div>
            <h3 className="gp-spec-review-section-title">Blueprint Summary</h3>
            <p className="gp-spec-review-content-desc">
              Confirm the structure, cast, and chapter direction before locking.
            </p>
          </div>
          {specId && (
            <Link
              to={buildProjectPath('/blueprint', projectId, { focus: specId })}
              className="btn btn-secondary btn-sm gp-spec-review-edit-link"
            >
              Edit in Blueprint
            </Link>
          )}
        </div>

        <div className="gp-spec-review-content-frame">
          <section className="gp-spec-review-content-block" aria-label="Blueprint essentials">
            <dl className="gp-spec-review-fields">
              <div className="gp-spec-review-field">
                <dt className="gp-spec-review-dt">Genre</dt>
                <dd className={`gp-spec-review-dd${genre ? '' : ' gp-spec-review-dd--empty'}`}>
                  {genre ?? EMPTY_FIELD_VALUE}
                </dd>
              </div>
              <div className="gp-spec-review-field">
                <dt className="gp-spec-review-dt">Target Audience</dt>
                <dd className={`gp-spec-review-dd${audience ? '' : ' gp-spec-review-dd--empty'}`}>
                  {audience ?? EMPTY_FIELD_VALUE}
                </dd>
              </div>
              <div className="gp-spec-review-field">
                <dt className="gp-spec-review-dt">Structure Framework</dt>
                <dd className={`gp-spec-review-dd${beatModel ? '' : ' gp-spec-review-dd--empty'}`}>
                  {beatModel ?? EMPTY_FIELD_VALUE}
                </dd>
              </div>
              <div className="gp-spec-review-field">
                <dt className="gp-spec-review-dt">Theme</dt>
                <dd className={`gp-spec-review-dd${theme ? '' : ' gp-spec-review-dd--empty'}`}>
                  {theme ?? EMPTY_FIELD_VALUE}
                </dd>
              </div>
              <div className="gp-spec-review-field">
                <dt className="gp-spec-review-dt">Chapters</dt>
                <dd className={`gp-spec-review-dd${specSummary.chapter_count == null ? ' gp-spec-review-dd--empty' : ''}`}>
                  {specSummary.chapter_count ?? EMPTY_FIELD_VALUE}
                </dd>
              </div>
              <div className="gp-spec-review-field">
                <dt className="gp-spec-review-dt">Target Words</dt>
                <dd className={`gp-spec-review-dd${specSummary.target_word_count == null ? ' gp-spec-review-dd--empty' : ''}`}>
                  {specSummary.target_word_count?.toLocaleString() ?? EMPTY_FIELD_VALUE}
                </dd>
              </div>
            </dl>
          </section>

          <section className="gp-spec-review-content-block" aria-label="Story direction">
            <div className="gp-spec-review-prose-field">
              <div className="gp-spec-review-dt">Reader Promise</div>
              <div className={`gp-spec-review-dd${promise ? '' : ' gp-spec-review-dd--empty'}`}>
                {promise ?? EMPTY_PROMISE_VALUE}
              </div>
            </div>

            <div className="gp-spec-review-prose-field">
              <div className="gp-spec-review-dt">World &amp; Setting</div>
              <div className={`gp-spec-review-dd${setting ? '' : ' gp-spec-review-dd--empty'}`}>
                {setting ?? EMPTY_SETTING_VALUE}
              </div>
            </div>
          </section>

          <section className="gp-spec-review-content-block" aria-label="Cast">
            <div className="gp-spec-review-cast">
              <div className="gp-spec-review-dt">Cast</div>
              {specSummary.characters.length > 0 ? (
                <div className="gp-spec-review-characters">
                  {specSummary.characters.map((char) => (
                    <div key={char.name} className="gp-spec-review-character">
                      <span className="gp-spec-review-character-name">{char.name}</span>
                      <span className="gp-spec-review-character-role">{char.role}</span>
                      {char.arc && <span className="gp-spec-review-character-arc">{char.arc}</span>}
                    </div>
                  ))}
                </div>
              ) : (
                <div className="gp-spec-review-dd gp-spec-review-dd--empty">
                  Characters will be populated once the Blueprint is fully generated. Review your story seed if you expected a cast.
                </div>
              )}
            </div>
          </section>
        </div>
      </div>

      {/* ── Zone 3: Decision area ── */}
      <div className="gp-spec-review-decision">
        <p className="gp-spec-review-mode-note">{workflowModeNote}</p>

        <label className="gp-spec-review-approval-row">
          <input
            type="checkbox"
            checked={reviewApproved}
            onChange={(e) => setReviewApproved(e.target.checked)}
            className="gp-spec-review-approval-checkbox"
            data-testid="spec-review-approval-checkbox"
          />
          <span className="gp-spec-review-approval-text">
            I have reviewed this Blueprint and I&apos;m ready to lock it.
          </span>
        </label>

        <div className="gp-spec-review-lock-area">
          {projectId && (
            <button
              className="btn btn-secondary gp-spec-review-lock-btn"
              type="button"
              onClick={onReturnToBlueprint}
            >
              Save Blueprint and return to Blueprint
            </button>
          )}
          <button
            className="btn btn-primary gp-spec-review-lock-btn"
            disabled={!canLock}
            onClick={onLockAndContinue}
          >
            {isSubmitting ? 'Locking Blueprint…' : 'Lock Blueprint and continue'}
          </button>
          {!isValid && (
            <p className="gp-spec-review-lock-hint">
              Resolve the Blueprint issues above before locking.
            </p>
          )}
          {isValid && !reviewApproved && (
            <p className="gp-spec-review-lock-hint">
              Confirm your review above to lock the Blueprint.
            </p>
          )}
        </div>

        <p className="gp-spec-review-decision-note">
          You can return to Blueprint now, or lock to continue through Guided Workflow.
        </p>
      </div>
    </div>
  );
}
