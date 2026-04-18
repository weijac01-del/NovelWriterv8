import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { BlueprintPage } from '../pages/BlueprintPage';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn(),
  getArtifactDetail: vi.fn(),
  saveArtifact: vi.fn().mockResolvedValue({ artifact_id: 'SPEC-001', artifact: {} }),
  listChildDocuments: vi.fn(),
  saveChildDocument: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', document_type: 'market_positioning', document: {} }),
}));

import { getArtifacts, getArtifactDetail, listChildDocuments } from '../api/client';

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'Archive Siege',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({
    handoff: { draft_ready: true, draft_blockers: [] },
    isExportReady: false,
    isSpecLocked: true,
    blueprintPersistence: 'read_only',
  }),
}));

describe('Blueprint locked-state behavior', () => {
  beforeEach(() => {
    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [{ artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'locked', revision_count: 1 }],
    } as never);
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        title: 'Archive Siege',
        genre: 'Thriller',
        premise: 'A city archive becomes a weapon.',
        setting: 'The National Archive district',
      },
    } as never);
    vi.mocked(listChildDocuments).mockResolvedValue({
      documents: [
        {
          document_type: 'world_setting',
          setting_overview: 'A city archive where records can alter public memory.',
          world_rules: ['Records can only be edited inside the vault'],
        },
      ],
      total: 1,
    } as never);
  });

  it('renders writer-facing locked header copy and coherent locked card affordances', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    expect(await screen.findByText('Blueprint Sections')).toBeInTheDocument();
    expect(screen.getByText(/Locked · Blueprint decisions are preserved and available for read-only review/i)).toBeInTheDocument();
    expect(screen.getByText(/Blueprint is locked for writing, and each section remains available for review/i)).toBeInTheDocument();
    expect(screen.getByText('Persistence: Read-only. This surface is locked for review and does not allow edits.')).toBeInTheDocument();

    const worldCard = screen.getByTestId('blueprint-section-card-world_setting');
    expect(worldCard).toHaveTextContent('In progress');
    expect(worldCard).toHaveTextContent('Locked with partial guidance recorded for this section.');
    expect(worldCard).toHaveTextContent('Review section');

    await user.click(screen.getAllByRole('button', { name: 'Review section' })[0]);
    expect(screen.getByText(/open in read-only mode/i)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Save Section' })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Done reviewing' })).toBeInTheDocument();
  });

  it('renders captured detail values in modal and keeps card state aligned with visible content', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-open-section-world_setting'));
    const modal = screen.getByTestId('blueprint-section-modal');
    expect(screen.getAllByText('A city archive where records can alter public memory.').length).toBeGreaterThan(0);
    expect(screen.getByText(/Records can only be edited inside the vault/i)).toBeInTheDocument();
    expect(within(modal).queryByText(/No section guidance is recorded yet/i)).not.toBeInTheDocument();
  });

  it('shows an intentional compact empty state when a locked section has no captured detail', async () => {
    vi.mocked(listChildDocuments).mockResolvedValueOnce({ documents: [], total: 0 } as never);

    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-open-section-revision_guardrails'));
    expect(screen.getByText('No section guidance is recorded yet for this project.')).toBeInTheDocument();
    expect(screen.getByText('This section will show your Blueprint decisions here once they are captured.')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Done reviewing' })).toBeInTheDocument();
  });

  it('uses legacy seeded Blueprint artifacts for locked review cards when child documents are still absent', async () => {
    vi.mocked(getArtifacts).mockResolvedValueOnce({
      artifacts: [
        { artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'locked', revision_count: 1 },
        { artifact_id: 'STRUCT-001', type: 'structure_model', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'CHARMAP-001', type: 'character_map', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'RELMAP-001', type: 'relationship_map', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'WORLD-001', type: 'world_rules', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'SCENES-001', type: 'scene_plan', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'NOTES-001', type: 'planning_notes', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'REV-001', type: 'revision_log', lock_status: 'unlocked', revision_count: 1 },
      ],
    } as never);
    vi.mocked(listChildDocuments).mockResolvedValueOnce({ documents: [], total: 0 } as never);
    vi.mocked(getArtifactDetail).mockImplementation(async (artifactId: string) => {
      if (artifactId === 'SPEC-001') {
        return {
          artifact: {
            metadata: { summary: 'Archive Siege locked flagship Blueprint.' },
            governance: { notes: ['Blueprint remains locked for downstream review.'] },
            mode_metadata: { mode_note: 'Keep the suspense-clipped line pressure visible.' },
          },
        } as never;
      }
      if (artifactId === 'STRUCT-001') {
        return {
          artifact: {
            metadata: { summary: 'Beat scaffold derived from the approved Blueprint.' },
            framework_notes: 'The story runs on a Save the Cat thriller cadence.',
            beat_scaffold: [
              { label: 'Opening image', chapter_title: 'Opening Move' },
              { label: 'Catalyst', chapter_title: 'Middle Shift' },
              { label: 'Final image', chapter_title: 'Closing File' },
            ],
          },
        } as never;
      }
      if (artifactId === 'CHARMAP-001') {
        return {
          artifact: {
            metadata: { summary: 'Character logic stays governed upstream.' },
            entries: [
              { name: 'Mara Vale', role: 'Protagonist' },
              { name: 'Jonah Reed', role: 'Investigative ally' },
            ],
          },
        } as never;
      }
      if (artifactId === 'RELMAP-001') {
        return { artifact: { entries: [{ label: 'Frictional alliance', dynamic: 'Truth first, trust second.' }] } } as never;
      }
      if (artifactId === 'WORLD-001') {
        return {
          artifact: {
            metadata: { summary: 'World rules define what records can change and what breaks.' },
            entries: [{ domain: 'records', rule: 'Every rewrite leaves a visible checksum scar.' }],
          },
        } as never;
      }
      if (artifactId === 'SCENES-001') {
        return {
          artifact: {
            metadata: { summary: 'Chapter spine tracks the governed chapter path.' },
            rows: [
              { chapter_number: 1, title: 'Opening Move', structure_role: 'Opening image' },
              { chapter_number: 2, title: 'Middle Shift', structure_role: 'Catalyst' },
              { chapter_number: 3, title: 'Closing File', structure_role: 'Final image' },
            ],
          },
        } as never;
      }
      if (artifactId === 'NOTES-001') {
        return {
          artifact: {
            notes: [
              { label: 'Runtime posture', text: 'Keep pressure clipped and scene-led.' },
              { label: 'Revision guardrail', text: 'Do not soften the public-truth stakes.' },
            ],
          },
        } as never;
      }
      if (artifactId === 'REV-001') {
        return {
          artifact: {
            metadata: { summary: 'Revision guardrails were captured after editorial review.' },
            passes: [{ summary: 'Tightened evidentiary stakes without softening the thriller pace.' }],
          },
        } as never;
      }
      return { artifact: {} } as never;
    });

    renderWithProviders(<BlueprintPage />);

    expect(await screen.findByTestId('blueprint-section-card-story_structure')).toHaveTextContent('In progress');
    expect(screen.getByTestId('blueprint-section-card-cast')).toHaveTextContent('In progress');
    expect(screen.getByTestId('blueprint-section-card-style_editorial_intent')).toHaveTextContent('In progress');
    expect(screen.queryByText('Locked, but no section guidance is recorded yet.')).not.toBeInTheDocument();
  });

  it('recovers legacy Blueprint section state even when no spec artifact is resolved', async () => {
    vi.mocked(getArtifacts).mockResolvedValueOnce({
      artifacts: [
        { artifact_id: 'STRUCT-001', type: 'structure_model', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'CHARMAP-001', type: 'character_map', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'RELMAP-001', type: 'relationship_map', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'WORLD-001', type: 'world_rules', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'SCENES-001', type: 'scene_plan', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'NOTES-001', type: 'planning_notes', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'REV-001', type: 'revision_log', lock_status: 'unlocked', revision_count: 1 },
      ],
    } as never);
    vi.mocked(listChildDocuments).mockResolvedValueOnce({ documents: [], total: 0 } as never);
    vi.mocked(getArtifactDetail).mockImplementation(async (artifactId: string) => {
      if (artifactId === 'STRUCT-001') {
        return {
          artifact: {
            metadata: { summary: 'Beat scaffold derived from the approved Blueprint.' },
            framework_notes: 'The story runs on a Save the Cat thriller cadence.',
            beat_scaffold: [
              { label: 'Opening image', chapter_title: 'Opening Move' },
              { label: 'Catalyst', chapter_title: 'Middle Shift' },
              { label: 'Final image', chapter_title: 'Closing File' },
            ],
          },
        } as never;
      }
      if (artifactId === 'CHARMAP-001') {
        return {
          artifact: {
            metadata: { summary: 'Character logic stays governed upstream.' },
            entries: [
              { name: 'Mara Vale', role: 'Protagonist' },
              { name: 'Jonah Reed', role: 'Investigative ally' },
            ],
          },
        } as never;
      }
      if (artifactId === 'RELMAP-001') {
        return { artifact: { entries: [{ label: 'Frictional alliance', dynamic: 'Truth first, trust second.' }] } } as never;
      }
      if (artifactId === 'WORLD-001') {
        return {
          artifact: {
            metadata: { summary: 'World rules define what records can change and what breaks.' },
            entries: [{ domain: 'records', rule: 'Every rewrite leaves a visible checksum scar.' }],
          },
        } as never;
      }
      if (artifactId === 'SCENES-001') {
        return {
          artifact: {
            metadata: { summary: 'Chapter spine tracks the governed chapter path.' },
            rows: [
              { chapter_number: 1, title: 'Opening Move', structure_role: 'Opening image' },
              { chapter_number: 2, title: 'Middle Shift', structure_role: 'Catalyst' },
              { chapter_number: 3, title: 'Closing File', structure_role: 'Final image' },
            ],
          },
        } as never;
      }
      if (artifactId === 'NOTES-001') {
        return {
          artifact: {
            notes: [
              { label: 'Runtime posture', text: 'Keep pressure clipped and scene-led.' },
              { label: 'Revision guardrail', text: 'Do not soften the public-truth stakes.' },
            ],
          },
        } as never;
      }
      if (artifactId === 'REV-001') {
        return {
          artifact: {
            metadata: { summary: 'Revision guardrails were captured after editorial review.' },
            passes: [{ summary: 'Tightened evidentiary stakes without softening the thriller pace.' }],
          },
        } as never;
      }
      return { artifact: {} } as never;
    });

    renderWithProviders(<BlueprintPage />);

    const storyStructureCard = await screen.findByTestId('blueprint-section-card-story_structure');
    const castCard = screen.getByTestId('blueprint-section-card-cast');
    expect(storyStructureCard).toHaveTextContent('In progress');
    expect(castCard).toHaveTextContent('In progress');
    expect(screen.queryByTestId('blueprint-fresh-state')).not.toBeInTheDocument();
    expect(storyStructureCard).not.toHaveTextContent('Locked, but no section guidance is recorded yet.');
    expect(castCard).not.toHaveTextContent('Locked, but no section guidance is recorded yet.');
  });

  it('does not show false not-started semantics while section-status data is still loading', async () => {
    vi.mocked(listChildDocuments).mockImplementation(
      () => new Promise((resolve) => setTimeout(() => resolve({ documents: [], total: 0 }), 20)) as never,
    );

    renderWithProviders(<BlueprintPage />);

    expect(await screen.findByText('Loading Blueprint section status…')).toBeInTheDocument();
    expect(screen.queryByText('Not started')).not.toBeInTheDocument();
  });
});
