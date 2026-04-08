import type { ChildDocumentType } from '../../types/api';

export interface ChildDocSummaryProps {
  docType: ChildDocumentType;
  doc: Record<string, unknown>;
}

/** Meaningful summary preview shown on a child-doc card when not in edit mode. */
export function ChildDocSummary({ docType, doc }: ChildDocSummaryProps) {
  const summaryStyle = { fontSize: '0.75rem', color: 'var(--color-text-muted)', marginBottom: 8, lineHeight: 1.5 };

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
        <div data-testid={`child-doc-summary-${docType}`} style={summaryStyle}>
          <strong>{chars.length} character{chars.length !== 1 ? 's' : ''}</strong>
          {' · '}
          <span>{rels.length} relationship{rels.length !== 1 ? 's' : ''}</span>
          {leadNames && <div style={{ marginTop: 2 }}>{leadNames}</div>}
        </div>
      );
    }

    case 'story_structure': {
      const beatModel = (doc.beat_model as string) || '—';
      const frameworkId = (doc.framework_id as string) || null;
      const actCount = Array.isArray(doc.act_summaries) ? (doc.act_summaries as unknown[]).length : 0;
      return (
        <div data-testid={`child-doc-summary-${docType}`} style={summaryStyle}>
          <strong>{beatModel}</strong>
          {frameworkId && <span> · {frameworkId}</span>}
          {actCount > 0 && <span> · {actCount} act{actCount !== 1 ? 's' : ''}</span>}
        </div>
      );
    }

    case 'world_setting': {
      const locationCount = Array.isArray(doc.locations) ? (doc.locations as unknown[]).length : 0;
      const ruleCount = Array.isArray(doc.world_rules) ? (doc.world_rules as unknown[]).length : 0;
      const overview = (doc.setting_overview as string) ?? '';
      const snippet = overview.length > 100 ? overview.slice(0, 100) + '…' : overview;
      return (
        <div data-testid={`child-doc-summary-${docType}`} style={summaryStyle}>
          <span>{locationCount} location{locationCount !== 1 ? 's' : ''}</span>
          {' · '}
          <span>{ruleCount} world rule{ruleCount !== 1 ? 's' : ''}</span>
          {snippet && <div style={{ marginTop: 2 }}>{snippet}</div>}
        </div>
      );
    }

    case 'chapter_outline_document': {
      const chapterCount = (doc.chapter_count as number) ?? 0;
      const wordCount = (doc.target_word_count as number) ?? 0;
      const povPlan = (doc.pov_plan as string) || null;
      return (
        <div data-testid={`child-doc-summary-${docType}`} style={summaryStyle}>
          <strong>{chapterCount} chapter{chapterCount !== 1 ? 's' : ''}</strong>
          {' · '}
          <span>{wordCount.toLocaleString()} words</span>
          {povPlan && <div style={{ marginTop: 2 }}>POV: {povPlan}</div>}
        </div>
      );
    }

    case 'market_positioning': {
      const genre = (doc.genre as string) || '—';
      const subgenre = (doc.subgenre as string) || null;
      const audience = (doc.audience_segment as string) || null;
      return (
        <div data-testid={`child-doc-summary-${docType}`} style={summaryStyle}>
          <strong>{genre}{subgenre ? ` / ${subgenre}` : ''}</strong>
          {audience && <div style={{ marginTop: 2 }}>Audience: {audience}</div>}
        </div>
      );
    }

    case 'revision_plan': {
      const priorityCount = Array.isArray(doc.priorities) ? (doc.priorities as unknown[]).length : 0;
      const constraintCount = Array.isArray(doc.non_regression_constraints)
        ? (doc.non_regression_constraints as unknown[]).length
        : 0;
      return (
        <div data-testid={`child-doc-summary-${docType}`} style={summaryStyle}>
          <span>{priorityCount} priorit{priorityCount !== 1 ? 'ies' : 'y'}</span>
          {' · '}
          <span>{constraintCount} constraint{constraintCount !== 1 ? 's' : ''}</span>
        </div>
      );
    }

    default:
      return null;
  }
}
