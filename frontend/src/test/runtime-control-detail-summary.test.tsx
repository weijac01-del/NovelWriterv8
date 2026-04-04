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
          summary: 'Editorial gating signals',
          downstream_effects: ['Affects editorial gate outcomes'],
          payload_preview: { thresholds: { drift: 0.2 } },
        }}
      />,
    );

    expect(screen.getByText('Semantic gating')).toBeInTheDocument();
    expect(screen.getByText(/Affects editorial gate outcomes/i)).toBeInTheDocument();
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
});
