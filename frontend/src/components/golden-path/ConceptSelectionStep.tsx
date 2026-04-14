import type { GoldenPathConceptCandidate } from '../../types/api';

interface ConceptSelectionStepProps {
  concepts: GoldenPathConceptCandidate[];
  autoSelectedConceptId?: string | null;
  selectedConceptId?: string | null;
  isSubmitting: boolean;
  onGreenlight: (conceptId: string) => void;
}

export function ConceptSelectionStep({
  concepts,
  autoSelectedConceptId,
  selectedConceptId,
  isSubmitting,
  onGreenlight,
}: ConceptSelectionStepProps) {
  const recommendedId = autoSelectedConceptId ?? (concepts.length > 0 ? concepts[0].concept.metadata.id : null);

  return (
    <div className="gp-concepts">
      <div className="gp-concepts-header">
        <h2 className="gp-concepts-title">Choose Your Concept</h2>
        <p className="gp-concepts-subtitle">
          We generated {concepts.length} original concept{concepts.length === 1 ? '' : 's'} for your story. Pick the one that excites you most.
        </p>
        {recommendedId && !isSubmitting && (
          <div style={{ marginTop: 'var(--space-3)' }}>
            <button
              className="btn btn-secondary btn-sm"
              onClick={() => onGreenlight(recommendedId)}
              style={{ gap: '0.5rem' }}
            >
              🎲 Surprise me — use the recommended concept
            </button>
          </div>
        )}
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
                  {candidate.selection_reason && (
                    <p className="gp-concept-card-score">{candidate.selection_reason}</p>
                  )}
                </div>
                {isAutoPick && <span className="badge badge-info">Recommended</span>}
              </div>

              <p className="gp-concept-card-logline">{candidate.concept.logline}</p>

              <dl className="gp-concept-card-meta">
                <div>
                  <dt>Target Audience</dt>
                  <dd>{candidate.concept.target_audience}</dd>
                </div>
                <div>
                  <dt>What makes it distinct</dt>
                  <dd>{candidate.concept.differentiation}</dd>
                </div>
                <div>
                  <dt>Core tropes</dt>
                  <dd>
                    {candidate.concept.trope_bundle.must.length > 0
                      ? candidate.concept.trope_bundle.must.join(', ')
                      : '—'}
                  </dd>
                </div>
                <div>
                  <dt>Avoided tropes</dt>
                  <dd>
                    {candidate.concept.trope_bundle.avoid.length > 0
                      ? candidate.concept.trope_bundle.avoid.join(', ')
                      : '—'}
                  </dd>
                </div>
              </dl>

              {candidate.concept.risk_flags.length > 0 && (
                <div className="gp-concept-risks">
                  <strong>Editorial Notes</strong>
                  <ul className="gp-concept-risks-list">
                    {candidate.concept.risk_flags.map((flag, idx) => (
                      <li key={idx} className="gp-concept-risks-text">{flag}</li>
                    ))}
                  </ul>
                </div>
              )}

              <button
                className="btn btn-primary"
                disabled={isSubmitting}
                onClick={() => onGreenlight(conceptId)}
              >
                {isSubmitting ? 'Selecting…' : 'Choose This Concept'}
              </button>
            </article>
          );
        })}
      </div>
    </div>
  );
}
