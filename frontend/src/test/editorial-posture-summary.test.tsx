import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';

import { EditorialPostureSummary } from '../components/workstation/EditorialPostureSummary';

describe('EditorialPostureSummary', () => {
  it('renders populated editorial controls without leaking raw objects', () => {
    render(
      <EditorialPostureSummary
        editorialPosture={{
          revision_priorities: ['Maintain causality', 'Protect voice'],
          non_regression_constraints: ['No timeline drift'],
          release_bundle: { required_artifacts: ['manuscript', 'qa_report'] },
          active_evaluators: ['continuity', 'style'],
        }}
      />,
    );

    expect(screen.getByRole('heading', { name: /Active Editorial Controls/i })).toBeInTheDocument();
    expect(screen.getByText(/Maintain causality, Protect voice/)).toBeInTheDocument();
    expect(screen.getByText(/No timeline drift/)).toBeInTheDocument();
    expect(screen.getByText(/manuscript, qa_report/)).toBeInTheDocument();
    expect(screen.getByText(/continuity, style/)).toBeInTheDocument();
    expect(screen.queryByText(/\[object Object\]/i)).not.toBeInTheDocument();
  });

  it('returns null when posture has no displayable controls', () => {
    const { container } = render(<EditorialPostureSummary editorialPosture={{}} />);

    expect(container).toBeEmptyDOMElement();
  });
});
