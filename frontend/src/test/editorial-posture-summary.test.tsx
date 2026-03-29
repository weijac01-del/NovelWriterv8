import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { EditorialPostureSummary } from '../components/workstation/EditorialPostureSummary';

describe('editorial posture summary', () => {
  it('renders structured editorial posture without leaking machine-shaped object text', () => {
    render(
      <EditorialPostureSummary
        posture={{
          editorial_rule_pack_id: 'ERP-ORIGINALITY-PRESSURE-V1',
          abstraction_guardrail: 'Unknown-rights packs remain structured guidance only until provenance is cleared.',
          revision_priorities: [
            {
              label: 'Preserve local voice decisions',
              lane: 'line',
              severity: 'high',
              rationale: 'Protect recurring voice markers before freshness passes begin.',
            },
            {
              label: 'Escalate cliché pressure',
              lane: 'developmental',
              rationale: 'Inspect chapter-closing beats and repeated image fields first.',
            },
          ],
          qa_focus: ['originality drift', 'phrase-pattern collapse'],
          repair_bias: ['prefer targeted line revision before bounded regeneration'],
          runtime_control_notes: ['This packet is governed by the originality pressure editorial control pack.'],
          non_regression_constraints: ['Do not flatten chapter-ending hooks.'],
          release_bundle: {
            required_artifacts: ['chapter_release_record', 'provenance_manifest'],
          },
        }}
      />,
    );

    expect(screen.getByText('ERP-ORIGINALITY-PRESSURE-V1')).toBeInTheDocument();
    expect(screen.getByText(/Preserve local voice decisions — Lane: line — Severity: high — Protect recurring voice markers before freshness passes begin\./)).toBeInTheDocument();
    expect(screen.getByText(/Escalate cliché pressure — Lane: developmental — Inspect chapter-closing beats and repeated image fields first\./)).toBeInTheDocument();
    expect(screen.getByText(/originality drift/)).toBeInTheDocument();
    expect(screen.getByText(/phrase-pattern collapse/)).toBeInTheDocument();
    expect(screen.getByText(/chapter_release_record/)).toBeInTheDocument();
    expect(screen.getByText(/provenance_manifest/)).toBeInTheDocument();
    expect(screen.queryByText(/\[object Object\]/)).not.toBeInTheDocument();
  });
});
