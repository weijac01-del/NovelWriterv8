import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';

import { RuntimeControlDetailSummary } from '../components/workstation/RuntimeControlDetailSummary';

describe('RuntimeControlDetailSummary', () => {
  it('renders structured detail without object coercion leaks', () => {
    render(
      <RuntimeControlDetailSummary
        detail={{
          control_path: 'runtime_controls.selected_packs.editorial_rule_pack_id',
          group: 'Editorial Rules',
          selected_id: 'ERP-SEMANTIC-GATING-V1',
          label: 'Semantic gating',
          summary: 'QA gating signals',
          downstream_effects: ['Affects QA gate outcomes'],
          payload_preview: { thresholds: { drift: 0.2 } },
        }}
      />,
    );

    expect(screen.getByText('Semantic gating')).toBeInTheDocument();
    expect(screen.getByText(/Affects QA gate outcomes/i)).toBeInTheDocument();
    expect(screen.getByText(/thresholds/)).toBeInTheDocument();
    expect(screen.queryByText('[object Object]')).not.toBeInTheDocument();
  });

  it('renders truthful empty selection copy when no option is selected yet', () => {
    render(
      <RuntimeControlDetailSummary
        detail={{
          control_path: 'story_architecture.framework_id',
          group: 'Story Framework',
          selected_id: '',
          label: 'Unselected framework',
          summary: 'No story framework has been selected yet.',
          downstream_effects: ['Updates the selected story framework used by planning and governance.'],
        }}
      />,
    );

    expect(screen.getByText('Unselected framework')).toBeInTheDocument();
    expect(screen.getByText('Current setting: Not selected yet')).toBeInTheDocument();
  });

  it('renders generic unselected placeholder semantics without implying a real selection', () => {
    render(
      <RuntimeControlDetailSummary
        detail={{
          control_path: 'runtime_controls.genre_bundle_id',
          group: 'Genre Bundle',
          selected_id: '',
          label: 'Unselected Genre Bundle',
          summary: 'No selection has been recorded for this runtime control yet.',
          gating_status: 'available-unselected',
          provenance: { source: 'repo', rights: 'unknown' },
          downstream_effects: ['Shapes planning expectations and editorial context.'],
          default_behavior: 'Genre Bundle remains an explicit project control surface.',
        }}
      />,
    );

    expect(screen.getByText('Unselected Genre Bundle')).toBeInTheDocument();
    expect(screen.getByText('Current setting: Not selected yet')).toBeInTheDocument();
    expect(screen.getByText('Source: repo · Rights: unknown')).toBeInTheDocument();
    expect(screen.queryByText(/Selection ID:/i)).not.toBeInTheDocument();
  });
});
