/**
 * Focused tests for V2ImportModal — error normalization, target context display,
 * and commit-failure review-context preservation.
 *
 * Covers:
 * - upload-path error normalization for thrown string
 * - upload-path error normalization for thrown Error
 * - upload-path error normalization for thrown { message } object
 * - commit-path error normalization for thrown string / Error / { message } object
 * - commit failure preserves review panel (review context not discarded)
 * - commit can be retried from commit-error state
 * - rendering of explicit target context (projectId / documentId)
 * - idle state renders file input
 * - committed state renders success message
 */
import { describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { V2ImportModal } from '../features/imports/v2/V2ImportModal';
import type { ReviewArtifact } from '../features/imports/v2/types';

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function makeAcceptableArtifact(overrides: Partial<ReviewArtifact> = {}): ReviewArtifact {
  return {
    target_summary: 'story_bible: Test',
    result_status: 'ok',
    parsed_fields: {},
    synthesized_preview: 'Preview text',
    warnings: [],
    open_questions: [],
    unmapped_source_material: [],
    validation_failures: [],
    classification: 'acceptable',
    ...overrides,
  };
}

const DEFAULT_PROPS = {
  open: true,
  onOpenChange: vi.fn(),
  projectId: 'PROJ-001',
  documentKind: 'chapter_packet' as const,
  documentId: 'DOC-001',
  documentLabel: 'Chapter Packet',
  onUpload: vi.fn(),
  onCommit: vi.fn(),
};

function renderModal(overrides: Partial<typeof DEFAULT_PROPS> = {}) {
  const props = { ...DEFAULT_PROPS, ...overrides };
  return render(<V2ImportModal {...props} />);
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

describe('V2ImportModal — target context display', () => {
  it('renders the document label in the dialog title', () => {
    renderModal();
    expect(screen.getByRole('dialog')).toBeInTheDocument();
    expect(screen.getByText(/Import Planning Data — Chapter Packet/i)).toBeInTheDocument();
  });

  it('renders explicit projectId and documentId as target context', () => {
    renderModal();
    expect(screen.getByText(/PROJ-001/)).toBeInTheDocument();
    expect(screen.getByText(/DOC-001/)).toBeInTheDocument();
  });

  it('renders the document kind in the target document type line', () => {
    renderModal();
    expect(screen.getByText(/chapter_packet/i)).toBeInTheDocument();
  });
});

describe('V2ImportModal — idle / file input state', () => {
  it('renders a file input in idle state', () => {
    renderModal();
    expect(screen.getByLabelText(/Select result file/i)).toBeInTheDocument();
  });

  it('does not show an error alert in idle state', () => {
    renderModal();
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  });
});

describe('V2ImportModal — upload-path error normalization', () => {
  it('surfaces the thrown string message verbatim on upload failure', async () => {
    const onUpload = vi.fn().mockRejectedValue('Network timeout during upload');
    const user = userEvent.setup();
    renderModal({ onUpload });

    const input = screen.getByLabelText(/Select result file/i);
    await user.upload(input, new File(['{}'], 'result.json', { type: 'application/json' }));

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent('Network timeout during upload');
    });
  });

  it('surfaces the Error.message on upload failure when an Error is thrown', async () => {
    const onUpload = vi.fn().mockRejectedValue(new Error('Invalid JSON structure'));
    const user = userEvent.setup();
    renderModal({ onUpload });

    const input = screen.getByLabelText(/Select result file/i);
    await user.upload(input, new File(['{}'], 'result.json', { type: 'application/json' }));

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent('Invalid JSON structure');
    });
  });

  it('surfaces the .message field on upload failure when a plain object is thrown', async () => {
    const onUpload = vi.fn().mockRejectedValue({ message: 'Schema validation failed' });
    const user = userEvent.setup();
    renderModal({ onUpload });

    const input = screen.getByLabelText(/Select result file/i);
    await user.upload(input, new File(['{}'], 'result.json', { type: 'application/json' }));

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent('Schema validation failed');
    });
  });

  it('falls back to "Upload failed" when an unknown error shape is thrown during upload', async () => {
    const onUpload = vi.fn().mockRejectedValue(null);
    const user = userEvent.setup();
    renderModal({ onUpload });

    const input = screen.getByLabelText(/Select result file/i);
    await user.upload(input, new File(['{}'], 'result.json', { type: 'application/json' }));

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent('Upload failed');
    });
  });

  it('does not fall back to a generic message when the thrown string is non-empty', async () => {
    const onUpload = vi.fn().mockRejectedValue('Specific API rejection');
    const user = userEvent.setup();
    renderModal({ onUpload });

    const input = screen.getByLabelText(/Select result file/i);
    await user.upload(input, new File(['{}'], 'result.json', { type: 'application/json' }));

    await waitFor(() => {
      const alert = screen.getByRole('alert');
      expect(alert).toHaveTextContent('Specific API rejection');
      expect(alert).not.toHaveTextContent('Upload failed');
    });
  });
});

describe('V2ImportModal — commit-path error normalization', () => {
  it('surfaces the .message field on commit failure when a plain object is thrown', async () => {
    const artifact = makeAcceptableArtifact();
    const onUpload = vi.fn().mockResolvedValue(artifact);
    const onCommit = vi.fn().mockRejectedValue({ message: 'Commit conflict detected' });
    const user = userEvent.setup();
    renderModal({ onUpload, onCommit });

    // Upload first
    const input = screen.getByLabelText(/Select result file/i);
    await user.upload(input, new File(['{}'], 'result.json', { type: 'application/json' }));

    // Wait for review panel
    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Approve & Commit/i })).toBeInTheDocument();
    });

    // Commit
    await user.click(screen.getByRole('button', { name: /Approve & Commit/i }));

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent('Commit conflict detected');
      // Review panel must be preserved — user can retry
      expect(screen.getByRole('button', { name: /Approve & Commit/i })).toBeInTheDocument();
    });
  });

  it('surfaces Error.message on commit failure when an Error is thrown', async () => {
    const artifact = makeAcceptableArtifact();
    const onUpload = vi.fn().mockResolvedValue(artifact);
    const onCommit = vi.fn().mockRejectedValue(new Error('Server rejected commit'));
    const user = userEvent.setup();
    renderModal({ onUpload, onCommit });

    const input = screen.getByLabelText(/Select result file/i);
    await user.upload(input, new File(['{}'], 'result.json', { type: 'application/json' }));

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Approve & Commit/i })).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: /Approve & Commit/i }));

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent('Server rejected commit');
      // Review panel must be preserved — user can retry
      expect(screen.getByRole('button', { name: /Approve & Commit/i })).toBeInTheDocument();
    });
  });

  it('falls back to "Commit failed" when an unknown error shape is thrown during commit', async () => {
    const artifact = makeAcceptableArtifact();
    const onUpload = vi.fn().mockResolvedValue(artifact);
    const onCommit = vi.fn().mockRejectedValue(undefined);
    const user = userEvent.setup();
    renderModal({ onUpload, onCommit });

    const input = screen.getByLabelText(/Select result file/i);
    await user.upload(input, new File(['{}'], 'result.json', { type: 'application/json' }));

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Approve & Commit/i })).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: /Approve & Commit/i }));

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent('Commit failed');
      // Review panel must be preserved — user can retry
      expect(screen.getByRole('button', { name: /Approve & Commit/i })).toBeInTheDocument();
    });
  });

  it('surfaces a thrown string verbatim on commit failure', async () => {
    const artifact = makeAcceptableArtifact();
    const onUpload = vi.fn().mockResolvedValue(artifact);
    const onCommit = vi.fn().mockRejectedValue('Governance lock prevents commit');
    const user = userEvent.setup();
    renderModal({ onUpload, onCommit });

    const input = screen.getByLabelText(/Select result file/i);
    await user.upload(input, new File(['{}'], 'result.json', { type: 'application/json' }));

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Approve & Commit/i })).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: /Approve & Commit/i }));

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent('Governance lock prevents commit');
      // Review panel must be preserved — user can retry
      expect(screen.getByRole('button', { name: /Approve & Commit/i })).toBeInTheDocument();
    });
  });

  it('does not show the file input after commit failure (review context not ejected to upload state)', async () => {
    const artifact = makeAcceptableArtifact();
    const onUpload = vi.fn().mockResolvedValue(artifact);
    const onCommit = vi.fn().mockRejectedValue(new Error('Conflict'));
    const user = userEvent.setup();
    renderModal({ onUpload, onCommit });

    const input = screen.getByLabelText(/Select result file/i);
    await user.upload(input, new File(['{}'], 'result.json', { type: 'application/json' }));

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Approve & Commit/i })).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: /Approve & Commit/i }));

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent('Conflict');
    });

    // File input must NOT be shown — we did not eject the user back to upload state
    expect(screen.queryByLabelText(/Select result file/i)).not.toBeInTheDocument();
  });

  it('allows retry after commit failure — successful retry transitions to committed state', async () => {
    const artifact = makeAcceptableArtifact();
    const onUpload = vi.fn().mockResolvedValue(artifact);
    const onCommit = vi.fn()
      .mockRejectedValueOnce(new Error('Transient failure'))
      .mockResolvedValueOnce(undefined);
    const user = userEvent.setup();
    renderModal({ onUpload, onCommit });

    const input = screen.getByLabelText(/Select result file/i);
    await user.upload(input, new File(['{}'], 'result.json', { type: 'application/json' }));

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Approve & Commit/i })).toBeInTheDocument();
    });

    // First attempt — fails
    await user.click(screen.getByRole('button', { name: /Approve & Commit/i }));

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent('Transient failure');
    });

    // Retry — succeeds
    await user.click(screen.getByRole('button', { name: /Approve & Commit/i }));

    await waitFor(() => {
      expect(screen.getByText(/Import committed successfully/i)).toBeInTheDocument();
    });
  });
});

describe('V2ImportModal — committed state', () => {
  it('shows success message after a successful commit', async () => {
    const artifact = makeAcceptableArtifact();
    const onUpload = vi.fn().mockResolvedValue(artifact);
    const onCommit = vi.fn().mockResolvedValue(undefined);
    const user = userEvent.setup();
    renderModal({ onUpload, onCommit });

    const input = screen.getByLabelText(/Select result file/i);
    await user.upload(input, new File(['{}'], 'result.json', { type: 'application/json' }));

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Approve & Commit/i })).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: /Approve & Commit/i }));

    await waitFor(() => {
      expect(screen.getByText(/Import committed successfully/i)).toBeInTheDocument();
    });
  });
});

describe('V2ImportModal — review panel commit gate', () => {
  it('disables commit button for non-acceptable classification', async () => {
    const artifact = makeAcceptableArtifact({ classification: 'incomplete' });
    const onUpload = vi.fn().mockResolvedValue(artifact);
    const user = userEvent.setup();
    renderModal({ onUpload });

    const input = screen.getByLabelText(/Select result file/i);
    await user.upload(input, new File(['{}'], 'result.json', { type: 'application/json' }));

    await waitFor(() => {
      const btn = screen.getByRole('button', { name: /Cannot Commit/i });
      expect(btn).toBeDisabled();
    });
  });

  it('enables commit button for acceptable classification', async () => {
    const artifact = makeAcceptableArtifact({ classification: 'acceptable' });
    const onUpload = vi.fn().mockResolvedValue(artifact);
    const onCommit = vi.fn().mockResolvedValue(undefined);
    const user = userEvent.setup();
    renderModal({ onUpload, onCommit });

    const input = screen.getByLabelText(/Select result file/i);
    await user.upload(input, new File(['{}'], 'result.json', { type: 'application/json' }));

    await waitFor(() => {
      const btn = screen.getByRole('button', { name: /Approve & Commit/i });
      expect(btn).not.toBeDisabled();
    });
  });
});
