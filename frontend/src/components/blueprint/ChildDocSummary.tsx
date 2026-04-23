import type { ChildDocumentType } from '../../types/api';

export interface ChildDocSummaryProps {
  docType: ChildDocumentType;
  doc: Record<string, unknown>;
}

/** Meaningful summary preview shown on a child-doc card when not in edit mode. */
export function ChildDocSummary({ docType, doc }: ChildDocSummaryProps) {
  const renderSignals = (signals: string[]) => {
    if (signals.length === 0) return <span className="text-xs text-muted">No meaningful section details captured yet.</span>;
    return <>{signals.join(' · ')}</>;
  };

  switch (docType) {
    case 'character_document': {
      const chars = (doc.characters as Array<{ name?: string }>) ?? [];
      const rels  = (doc.relationships as unknown[]) ?? [];
      const leadNames = chars
        .slice(0, 3)
        .map((c) => c.name)
        .filter(Boolean)
        .join(', ');
      return (
        <div data-testid={`child-doc-summary-${docType}`} className="blueprint-section-body-text">
          {renderSignals([
            chars.length > 0 ? `${chars.length} character${chars.length !== 1 ? 's' : ''}` : '',
            rels.length > 0 ? `${rels.length} relationship${rels.length !== 1 ? 's' : ''}` : '',
          ].filter(Boolean))}
          {leadNames && <div style={{ marginTop: 2 }}>{leadNames}</div>}
        </div>
      );
    }

    case 'story_structure': {
      const beatModel = (doc.beat_model as string) || '';
      const frameworkId = (doc.framework_id as string) || null;
      const actCount = Array.isArray(doc.act_summaries) ? (doc.act_summaries as unknown[]).length : 0;
      return (
        <div data-testid={`child-doc-summary-${docType}`} className="blueprint-section-body-text">
          {renderSignals([
            beatModel,
            frameworkId ?? '',
            actCount > 0 ? `${actCount} act${actCount !== 1 ? 's' : ''}` : '',
          ].filter(Boolean))}
        </div>
      );
    }

    case 'world_setting': {
      const locationCount = Array.isArray(doc.locations) ? (doc.locations as unknown[]).length : 0;
      const ruleCount = Array.isArray(doc.world_rules) ? (doc.world_rules as unknown[]).length : 0;
      const overview = (doc.setting_overview as string) ?? '';
      const snippet = overview.length > 100 ? overview.slice(0, 100) + '…' : overview;
      return (
        <div data-testid={`child-doc-summary-${docType}`} className="blueprint-section-body-text">
          {renderSignals([
            locationCount > 0 ? `${locationCount} location${locationCount !== 1 ? 's' : ''}` : '',
            ruleCount > 0 ? `${ruleCount} world rule${ruleCount !== 1 ? 's' : ''}` : '',
          ].filter(Boolean))}
          {snippet && <div style={{ marginTop: 2 }}>{snippet}</div>}
        </div>
      );
    }

    case 'chapter_outline_document': {
      const chapterCount = (doc.chapter_count as number) ?? 0;
      const wordCount = (doc.target_word_count as number) ?? 0;
      const povPlan = (doc.pov_plan as string) || null;
      return (
        <div data-testid={`child-doc-summary-${docType}`} className="blueprint-section-body-text">
          {renderSignals([
            chapterCount > 0 ? `${chapterCount} chapter${chapterCount !== 1 ? 's' : ''}` : '',
            wordCount > 0 ? `${wordCount.toLocaleString()} words` : '',
          ].filter(Boolean))}
          {povPlan && <div style={{ marginTop: 2 }}>POV: {povPlan}</div>}
        </div>
      );
    }

    case 'market_positioning': {
      const genre = (doc.genre as string) || '';
      const subgenre = (doc.subgenre as string) || null;
      const audience = (doc.audience_segment as string) || null;
      return (
        <div data-testid={`child-doc-summary-${docType}`} className="blueprint-section-body-text">
          {renderSignals([genre ? `${genre}${subgenre ? ` / ${subgenre}` : ''}` : '', audience ? `Audience: ${audience}` : ''].filter(Boolean))}
        </div>
      );
    }

    case 'revision_plan': {
      const priorityCount = Array.isArray(doc.priorities) ? (doc.priorities as unknown[]).length : 0;
      const constraintCount = Array.isArray(doc.non_regression_constraints)
        ? (doc.non_regression_constraints as unknown[]).length
        : 0;
      return (
        <div data-testid={`child-doc-summary-${docType}`} className="blueprint-section-body-text">
          {renderSignals([
            priorityCount > 0 ? `${priorityCount} priorit${priorityCount !== 1 ? 'ies' : 'y'}` : '',
            constraintCount > 0 ? `${constraintCount} constraint${constraintCount !== 1 ? 's' : ''}` : '',
          ].filter(Boolean))}
        </div>
      );
    }

    default:
      return null;
  }
}
