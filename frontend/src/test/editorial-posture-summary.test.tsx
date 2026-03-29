import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';

import { EditorialPostureSummary } from '../components/workstation/EditorialPostureSummary';

describe('EditorialPostureSummary', () => {
  it('renders writer-facing posture summaries', () => {
    render(
      <EditorialPostureSummary
        editorialPosture={{
          revision_priorities: ['Maintain causality', 'Protect voice'],
          non_regression_constraints: ['No timeline drift'],
          release_bundle: { required_artifacts: ['manuscript', 'qa_report'] },
        }}
      />,
    );

    expect(screen.getByText(/Maintain causality/)).toBeInTheDocument();
    expect(screen.getByText(/No timeline drift/)).toBeInTheDocument();
    expect(screen.getByText(/manuscript, qa_report/)).toBeInTheDocument();
  });
});
