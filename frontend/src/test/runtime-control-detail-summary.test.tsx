import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { RuntimeControlDetailSummary } from '../components/workstation/RuntimeControlDetailSummary';

describe('runtime control detail summary', () => {
  it('surfaces editorial rule pack payload as curated guidance and changes when the selected pack changes', () => {
    const detailA = {
      control_path: 'editorial_rules.editorial_rule_pack_id',
      group: 'Editorial rules',
      selected_id: 'ERP-SEMANTIC-GATING-V1',
      label: 'Semantic gating pack',
      summary: 'Structured abstraction-first gating.',
      provenance: {
        source: 'imported',
        rights: 'unknown',
        notes: 'Derived from imported evidence and surfaced as structured guidance only.',
      },
      gating_status: 'structured-abstraction-only',
      downstream_effects: [],
      payload_preview: {
        metadata: { id: 'ERP-SEMANTIC-GATING-V1', status: 'draft' },
        function: 'supplemental_semantic_ingestion_gating',
        goal: 'Protect source abstraction when semantic assets are surfaced downstream.',
        rules: [
          {
            rule_id: 'ERP-SEM-01',
            rule: 'Text-bearing payloads remain abstracted unless rights posture is verified.',
            rationale: 'Unknown-rights editorial assets must not become direct prose donors.',
            severity: 'strong',
          },
        ],
        diagnostic_questions: [
          'Does this asset preserve abstraction-only policy where required?',
        ],
        applicability: {
          scene_types: ['dialogue_exchange'],
          genres: ['all'],
          pov_modes: ['close_third'],
        },
        source_trace: ['Source Material/Working/semantic_pack_manifest.json'],
      },
    };

    const detailB = {
      ...detailA,
      selected_id: 'ERP-ORIGINALITY-PRESSURE-V1',
      label: 'Originality pressure pack',
      provenance: {
        source: 'generated',
        rights: 'owned',
        notes: 'Production editorial control pack.',
      },
      gating_status: 'writer-visible',
      payload_preview: {
        metadata: { id: 'ERP-ORIGINALITY-PRESSURE-V1', status: 'active' },
        function: 'originality_pressure',
        goal: 'Escalate originality pressure before line-level revision closes.',
        rules: [
          {
            rule_id: 'ERP-ORIG-01',
            rule: 'Escalate cliché pressure in chapter-closing beats and repeated image fields.',
            rationale: 'The pack should push revision effort toward originality-sensitive spans.',
            severity: 'high',
          },
        ],
        diagnostic_questions: [
          'Has the draft flattened into familiar phrase patterns?',
        ],
        applicability: {
          scene_types: ['reveal', 'chapter_closing'],
          genres: ['thriller'],
          pov_modes: ['mixed'],
        },
        source_trace: ['done/editorial/originality_pack.json'],
      },
    };

    const { rerender } = render(<RuntimeControlDetailSummary detail={detailA} />);

    expect(screen.getByText(/Protect source abstraction when semantic assets are surfaced downstream\./)).toBeInTheDocument();
    expect(screen.getByText(/Text-bearing payloads remain abstracted unless rights posture is verified\./)).toBeInTheDocument();
    expect(screen.getByText(/Does this asset preserve abstraction-only policy where required\?/)).toBeInTheDocument();
    expect(screen.getByText(/Abstraction-only guardrail:/)).toBeInTheDocument();

    rerender(<RuntimeControlDetailSummary detail={detailB} />);

    expect(screen.getByText(/Escalate originality pressure before line-level revision closes\./)).toBeInTheDocument();
    expect(screen.getByText(/Escalate cliché pressure in chapter-closing beats and repeated image fields\./)).toBeInTheDocument();
    expect(screen.getByText(/Has the draft flattened into familiar phrase patterns\?/)).toBeInTheDocument();
    expect(screen.queryByText(/Does this asset preserve abstraction-only policy where required\?/)).not.toBeInTheDocument();
  });
});
