import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { ChildDocSummary } from '../components/blueprint/ChildDocSummary';

describe('ChildDocSummary placeholder suppression', () => {
  it('hides zero-value theater and shows meaningful-empty copy', () => {
    render(
      <ChildDocSummary
        docType="chapter_outline_document"
        doc={{ chapter_count: 0, target_word_count: 0, pov_plan: '' }}
      />,
    );

    expect(screen.getByText(/No meaningful section details captured yet/i)).toBeInTheDocument();
    expect(screen.queryByText(/0 chapter/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/0 words/i)).not.toBeInTheDocument();
  });
});
