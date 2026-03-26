import type { GoldenPathConceptCandidate } from '../../types/api';

interface ConceptSelectionStepProps {
  runId: string;
  concepts: GoldenPathConceptCandidate[];
  autoSelectedConceptId?: string | null;
  selectedConceptId?: string | null;
  isSubmitting: boolean;
  onGreenlight: (conceptId: string) => void;
}

export function ConceptSelectionStep({
  runId,
  concepts,
  autoSelectedConceptId,
  selectedConceptId,
  isSubmitting,
  onGreenlight,
}: ConceptSelectionStepProps) {
  return (
    <div className="gp-concepts">
      <div className="gp-concepts-header">
        <h2 className="gp-concepts-title">Review Concepts &amp; Greenlight One</h2>
        <p className="gp-concepts-subtitle">
          NovelWriter has completed concept generation and scoring. Choose the concept you want to carry forward into the locked-spec, drafting, QA, and export stages.
        </p>
        <p className="gp-concepts-run-id">
          Run ID: <code>{runId}</code>
        </p>
      </div>

      <div className="gp-concepts-grid">
        {concepts.map((candidate) => {
          const conceptId = candidate.concept.metadata.id;
          const isAutoPick = conceptId === autoSelectedConceptId;
          const isSelected = conceptId === selectedConceptId;
          return (
            <article key={conceptId} className={`gp-concept-card ${isSelected ? 'gp-concept-card--selected' : ''}`}>
              <div className="gp-concept-card-header">
                <div>
                  <h3 className="gp-concept-card-title">{candidate.concept.metadata.summary}</h3>
                  <p className="gp-concept-card-score">Score: {candidate.total_score.toFixed(3)}</p>
                </div>
                {isAutoPick && <span className="badge badge-info">Auto-pick</span>}
              </div>

              <p className="gp-concept-card-logline">{candidate.concept.logline}</p>

              <dl className="gp-concept-card-meta">
                <div>
                  <dt>Audience</dt>
                  <dd>{candidate.concept.target_audience}</dd>
                </div>
                <div>
                  <dt>Differentiation</dt>
                  <dd>{candidate.concept.differentiation}</dd>
                </div>
                <div>
                  <dt>Must-use tropes</dt>
                  <dd>
                    {candidate.concept.trope_bundle.must.length > 0
                      ? candidate.concept.trope_bundle.must.join(', ')
                      : '—'}
                  </dd>
                </div>
                <div>
                  <dt>Avoid</dt>
                  <dd>
                    {candidate.concept.trope_bundle.avoid.length > 0
                      ? candidate.concept.trope_bundle.avoid.join(', ')
                      : '—'}
                  </dd>
                </div>
              </dl>

              {candidate.concept.risk_flags.length > 0 && (
                <div className="gp-concept-risks">
                  <strong>Risks</strong>
                  <ul>
                    {candidate.concept.risk_flags.map((risk) => (
                      <li key={risk}>{risk}</li>
                    ))}
                  </ul>
                </div>
              )}

              <button
                className="btn btn-primary"
                disabled={isSubmitting}
                onClick={() => onGreenlight(conceptId)}
              >
                {isSubmitting ? 'Greenlighting…' : 'Greenlight This Concept'}
              </button>
            </article>
          );
        })}
      </div>
    </div>
  );
}
