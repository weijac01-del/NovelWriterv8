import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { EditorPage } from '../pages/EditorPage';
import { renderWithRoute } from './utils';
import { useEditorStore } from '../store/editorStore';

vi.mock('../api/client', () => ({
  getArtifactDetail: vi.fn(),
  getArtifactEditorProfile: vi.fn(),
  saveArtifact: vi.fn(),
  validateArtifact: vi.fn(),
  validateAndLockArtifact: vi.fn(),
  unlockArtifact: vi.fn(),
}));

import {
  getArtifactDetail,
  getArtifactEditorProfile,
  saveArtifact,
  validateArtifact,
  validateAndLockArtifact,
} from '../api/client';

const genericArtifact = {
  metadata: {
    id: 'artifact-a',
    type: 'reference_note',
    status: 'ready',
    version: '1',
    created: '2026-01-01',
    updated: '2026-01-02',
    summary: 'Story summary text',
  },
  lock_status: 'unlocked',
};

const structuredProfile = {
  artifact_id: 'artifact-a',
  artifact_type: 'reference_note',
  canonical_mode: 'structured' as const,
  supported_modes: ['structured', 'raw'] as ['structured', 'raw'],
  guided_label: 'Guided Editor',
  source_mode_label: 'Advanced Source',
  json_schema: {
    type: 'object',
    properties: {
      metadata: { type: 'object', properties: { summary: { type: 'string' } } },
    },
  },
  ui_schema: {
    type: 'VerticalLayout',
    elements: [{ type: 'Control', scope: '#/properties/metadata/properties/summary', label: 'Summary' }],
  },
  manuscript_field: null,
};

describe('editor contract guardrails', () => {
  beforeEach(() => {
    useEditorStore.getState().resetForNewArtifact();
    vi.clearAllMocks();
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: genericArtifact, project_id: null } as never);
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({ ok: true, errors: [], artifact: genericArtifact, lock: { status: 'locked' } } as never);
    vi.mocked(saveArtifact).mockResolvedValue({ artifact_id: 'artifact-a', artifact: genericArtifact } as never);
  });

  it('shows a loading indicator while the editor profile is still fetching', async () => {
    vi.mocked(getArtifactEditorProfile).mockReturnValue(new Promise(() => {}) as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    expect(await screen.findByText(/Loading editor contract/i)).toBeInTheDocument();
    expect(screen.queryByDisplayValue('Story summary text')).not.toBeInTheDocument();
  });

  it('shows Guided editor unavailable when the profile request fails', async () => {
    vi.mocked(getArtifactEditorProfile).mockRejectedValue(new Error('422 Unsupported artifact type'));

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    expect(await screen.findByText(/Guided editor unavailable/i)).toBeInTheDocument();
    expect(screen.queryByDisplayValue('Story summary text')).not.toBeInTheDocument();
  });

  it('renders a JsonForms guided editor for non-owned documents with a real schema', async () => {
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(structuredProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    expect(await screen.findByDisplayValue('Story summary text')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Guided Editor' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Manuscript' })).not.toBeInTheDocument();
  });

  it('keeps raw source hidden by default and reveals it through the advanced toggle', async () => {
    const user = userEvent.setup();
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(structuredProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    expect(await screen.findByDisplayValue('Story summary text')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Advanced Source' })).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /show advanced source/i }));
    await user.click(screen.getByRole('button', { name: 'Advanced Source' }));

    expect(screen.getByRole('textbox')).toBeInTheDocument();
    expect(screen.getByDisplayValue(/Story summary text/)).toBeInTheDocument();
  });
});
