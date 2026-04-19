import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { GovernedContentProvider } from '../components/governed/GovernedContentProvider';
import { WorkstationPage } from '../pages/WorkstationPage';
import { renderWithRoute } from './utils';
import { useAppStore } from '../store/appStore';

const addToastMock = vi.fn();

function buildDefaultChapterResponse() {
  return {
    project_id: 'PROJ-001',
    spec_id: 'SPEC-001',
    packets: [{
      artifact_id: 'CHPK-1',
      packet_id: 'CHPK-1',
      chapter_id: 'CHPK-1',
      chapter_number: 1,
      title: 'Opening Move',
      queue_state: 'planned',
      approval_status: 'pending',
      spec_id: 'SPEC-001',
      spec_revision_id: 'SPEC-001',
      planning_row_id: 'ROW-1',
      planning_snapshot: { summary: 'Scene packet summary', planning_notes: 'Packet notes' },
      trace_metadata: {},
      manuscript_html: '<p>Draft text</p>',
      manuscript_revision_ids: [],
      continuity_proposals: [],
      qa_gate_results: [],
      revision_tasks: [],
      revision_lane_summary: [],
      blocking_reasons: [],
      regeneration_budget: 1,
      regeneration_used: 0,
      state_history: [],
      checkpoint_id: 'draft',
      release_ready: false,
      release_blockers: [],
    }],
    release_state: { ready: false, approved_count: 0, total_count: 1, blockers: [] },
  } as const;
}

function buildDefaultWritingStudioChaptersResponse(overrides: Partial<{
  prose: string;
  versions: Array<{ version_id: string; manuscript_html: string; source: string; freshness_state: string; created_at: string; parent_version_id: string | null; }>;
  active_version_id: string | null;
}> = {}) {
  return {
    project_id: 'PROJ-001',
    chapters: [{
      chapter_id: 'CHPK-1',
      packet_id: 'CHPK-1',
      chapter_number: 1,
      title: 'Opening Move',
      prose: overrides.prose ?? '<p>Draft text</p>',
      active_version_id: overrides.active_version_id ?? null,
      versions: overrides.versions ?? [],
      chapter_state: 'fresh',
    }],
  };
}

function createDeferred<T>() {
  let resolve: (value: T | PromiseLike<T>) => void = () => {};
  let reject: (reason?: unknown) => void = () => {};
  const promise = new Promise<T>((res, rej) => {
    resolve = res;
    reject = rej;
  });
  return { promise, resolve, reject };
}

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [{ artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'locked', revision_count: 1 }],
  }),
  getArtifactDetail: vi.fn().mockResolvedValue({
    artifact: { title: 'Archive Siege', genre: 'Thriller', premise: 'A city archive becomes a weapon.', tone: 'Pressured' },
  }),
  getChapterPackets: vi.fn().mockImplementation(() => Promise.resolve(buildDefaultChapterResponse())),
  getWritingStudioChapters: vi.fn().mockImplementation(() => Promise.resolve(buildDefaultWritingStudioChaptersResponse())),
  saveWritingStudioChapter: vi.fn().mockResolvedValue({ ok: true }),
  revertWritingStudioChapter: vi.fn().mockResolvedValue({ ok: true, chapter: { chapter_id: 'CHPK-1', prose: '<p>Reverted prose</p>', versions: [], active_version_id: null } }),
  getPlanningGrid: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-001',
    rows: [{
      id: 'ROW-1',
      order: 1,
      spec_id: 'SPEC-001',
      chapter_number: 1,
      title: 'Opening Move',
      structure_role: 'Act I',
      pov: 'Maya',
      target_words: 2500,
      status: 'planned',
      notes: 'Introduce the breach.',
    }],
  }),
  listChildDocuments: vi.fn().mockResolvedValue({
    documents: [{ document_type: 'story_structure', act_summaries: ['Act I'], midpoint_turn: 'Reveal' }],
    total: 1,
  }),
  updateChapterPacket: vi.fn().mockImplementation(() => {
    const response = buildDefaultChapterResponse();
    return Promise.resolve({
      ok: true,
      packet: response.packets[0],
      release_state: response.release_state,
    });
  }),
  importChapterDraftPreview: vi.fn().mockResolvedValue({
    ok: true,
    filename: 'chapter.txt',
    file_type: 'txt',
    preview_content: '<p>Imported prose.</p>',
    word_count: 2,
    warnings: [],
  }),
  getProjectHandoffState: vi.fn().mockResolvedValue({
    spec_locked: true,
    planning_ready: true,
    project_lifecycle: 'drafting',
    draft_ready: true,
    actions: { draft: { allowed: true, reasons: [] } },
  }),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'Archive Siege',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
  }),
}));

vi.mock('../components/editor/TiptapManuscriptEditor', () => ({
  TiptapManuscriptEditor: ({ content, onChange, disabled }: { content: string; onChange: (next: string) => void; disabled?: boolean }) => (
    <div>
      <div data-testid="mock-editor-disabled">{disabled ? 'disabled' : 'editable'}</div>
      <div>{content}</div>
      <label htmlFor="mock-chapter-editor">Chapter editor</label>
      <textarea id="mock-chapter-editor" value={content} onChange={(event) => onChange(event.target.value)} />
      <button type="button" onClick={() => onChange('<p>Rewritten chapter</p>')}>rewrite</button>
      <button type="button" onClick={() => onChange('<p>Expanded chapter prose</p>')}>expand</button>
    </div>
  ),
}));

describe('Writing Studio', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.unstubAllGlobals();
    useAppStore.setState({ addToast: addToastMock });
  });

  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  it('shows a truthful initial save-state label for persisted chapter prose', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CHPK-1'));
    expect(screen.getByText('Saved')).toBeInTheDocument();
    expect(screen.queryByText('No saved changes yet')).not.toBeInTheDocument();
  });

  it('starts in the chapter list state', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    expect(await screen.findByTestId('writing-studio-chapter-list')).toBeInTheDocument();
    expect(screen.getAllByText('Opening Move').length).toBeGreaterThan(0);
    expect(screen.getByTestId('writing-studio-signal-state-CHPK-1')).toHaveTextContent('Fresh');
    expect(screen.getByTestId('writing-studio-signal-words-CHPK-1')).toHaveTextContent('2 words');
    expect(screen.getByLabelText('Open Chapter 1: Opening Move')).toBeInTheDocument();
    expect(screen.getByText('Open')).toBeInTheDocument();
    expect(screen.queryByText('Open chapter')).not.toBeInTheDocument();
  });

  it('uses writer-facing chapter status labels instead of backend queue jargon', async () => {
    const { getWritingStudioChapters } = await import('../api/client');
    vi.mocked(getWritingStudioChapters).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      chapters: [{
        chapter_id: 'CHPK-2',
        packet_id: 'CHPK-2',
        chapter_number: 2,
        title: 'Middle Shift',
        prose: '<p>Mid draft</p>',
        active_version_id: null,
        versions: [],
        chapter_state: 'impacted',
      }],
    } as never);
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    expect(await screen.findByTestId('writing-studio-signal-state-CHPK-2')).toHaveTextContent('Impacted');
    // Raw queue state names from the backend must not appear in the UI
    expect(screen.queryByText('continuity_review')).not.toBeInTheDocument();
  });

  it('opens the chapter editor, saves prose, and keeps drafting in the editor', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CHPK-1'));
    expect(screen.getByTestId('writing-studio-chapter-editor')).toBeInTheDocument();
    expect(screen.getByTestId('writing-studio-word-count')).toHaveTextContent('2 words');
    await user.click(screen.getByText('rewrite'));
    await user.click(screen.getByRole('button', { name: 'Save' }));

    await waitFor(() => expect(vi.mocked(saveWritingStudioChapter)).toHaveBeenCalled());
    expect(addToastMock).toHaveBeenCalledWith('Chapter prose saved.', 'success');
    await waitFor(() => expect(screen.getByTestId('writing-studio-chapter-editor')).toBeInTheDocument());
  });

  it('does not emit success toasts for autosave updates while drafting', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CHPK-1'));
    await user.click(screen.getByText('rewrite'));

    await waitFor(() => expect(vi.mocked(saveWritingStudioChapter)).toHaveBeenCalled(), { timeout: 4000 });
    expect(addToastMock).not.toHaveBeenCalledWith('Chapter prose saved.', 'success');
  });

  it('keeps the editor editable and prevents manual save overlap while autosave is in flight', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    const deferred = createDeferred<{ ok: boolean }>();
    vi.mocked(saveWritingStudioChapter).mockReturnValueOnce(deferred.promise as never);
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CHPK-1'));
    await user.click(screen.getByText('rewrite'));

    await waitFor(() => expect(vi.mocked(saveWritingStudioChapter)).toHaveBeenCalledTimes(1), { timeout: 4000 });
    expect(vi.mocked(saveWritingStudioChapter).mock.calls[0]?.[1]).toMatchObject({ prose: '<p>Rewritten chapter</p>' });
    await waitFor(() => expect(screen.getByRole('button', { name: 'Save' })).toBeDisabled());
    expect(screen.getByText('Saving…')).toBeInTheDocument();
    expect(screen.getByTestId('mock-editor-disabled')).toHaveTextContent('editable');

    await user.click(screen.getByText('expand'));
    await user.click(screen.getByRole('button', { name: 'Save' }));
    expect(vi.mocked(saveWritingStudioChapter)).toHaveBeenCalledTimes(1);

    deferred.resolve({ ok: true });
    await waitFor(() => expect(screen.getByText('Changes not saved yet')).toBeInTheDocument());
    expect(screen.getByRole('button', { name: 'Save' })).toBeEnabled();
    expect(addToastMock).not.toHaveBeenCalledWith('Chapter prose saved.', 'success');
  });

  it('shows manual-save-specific inline error text when manual save fails', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(saveWritingStudioChapter).mockRejectedValueOnce(new Error('save failed'));
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CHPK-1'));
    await user.click(screen.getByRole('button', { name: 'Save' }));

    await waitFor(() => expect(screen.getByText('Save failed')).toBeInTheDocument());
    expect(screen.queryByText('Autosave paused')).not.toBeInTheDocument();
  });

  it('shows autosave-specific inline error text and keeps editor editable when autosave fails', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(saveWritingStudioChapter).mockRejectedValueOnce(new Error('autosave failed'));
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CHPK-1'));
    await user.click(screen.getByText('rewrite'));

    await waitFor(() => expect(screen.getByText('Autosave paused')).toBeInTheDocument(), { timeout: 4000 });
    expect(screen.getByTestId('mock-editor-disabled')).toHaveTextContent('editable');
    expect(screen.getByRole('button', { name: 'Save' })).toBeEnabled();
  });

  it('toggles the read-only reference pane on and off', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByTestId('writing-studio-reference-pane')).toBeInTheDocument();
    await user.click(screen.getByTestId('writing-studio-reference-toggle'));
    expect(screen.queryByTestId('writing-studio-reference-pane')).not.toBeInTheDocument();
  });

  it('shows Blueprint Sections and Planning Documents as reference-only with owning-surface cues', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByTestId('reference-item-blueprint:premise_positioning')).toBeInTheDocument();
    expect(screen.getByTestId('reference-item-chapter-packet:CHPK-1')).toBeInTheDocument();
    await user.click(screen.getByTestId('writing-studio-open-CHPK-1'));
    expect(screen.getByTestId('writing-studio-reference-preview')).toHaveTextContent('Opening Move');
    expect(screen.getByTestId('writing-studio-reference-ownership')).toHaveTextContent('From Planning Studio');
    expect(screen.getByText('Scene Card:')).toBeInTheDocument();
    expect(screen.queryByText('Edit in Blueprint')).not.toBeInTheDocument();
    expect(screen.queryByText('Edit in Planning Studio')).not.toBeInTheDocument();
    expect(screen.queryByText(/Advanced Source/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Writer Actions/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Governance/i)).not.toBeInTheDocument();
  });

  it('surfaces governed writing cues as reachable read-only references', async () => {
    const user = userEvent.setup();
    vi.stubGlobal('fetch', vi.fn((url: string) => {
      const surface = (url as string).split('/').pop() ?? '';
      const emptyBundle = {
        bundle_id: `${surface}-bundle`,
        surface,
        schema_version: 'content.runtime-bundle.v1',
        description: `${surface} test bundle`,
        compactness_model: {},
        items: [],
      };
      if (surface !== 'writing_studio') {
        return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(emptyBundle) });
      }
      return Promise.resolve({
        ok: true,
        status: 200,
        json: () => Promise.resolve({
          ...emptyBundle,
          items: [
            {
              asset_id: 'scene_health',
              family: 'heuristics',
              subfamily: 'writing',
              kind: 'compact_reference',
              label: 'Scene Health',
              summary: 'Keep immediate scene pressure legible.',
              visibility: 'hidden_runtime_support',
              runtime_roles: ['diagnostics'],
              source_asset_path: 'content/test/scene_health.json',
              data: {
                reminders: [
                  'Give the scene a concrete immediate goal.',
                  'Increase friction so success stays uncertain.',
                ],
              },
            },
          ],
        }),
      });
    }));

    renderWithRoute(
      <GovernedContentProvider>
        <WorkstationPage />
      </GovernedContentProvider>,
      '/workstation',
      '/workstation',
    );

    expect(await screen.findByTestId('reference-item-governed-cue-scene_health')).toBeInTheDocument();
    await user.click(screen.getByTestId('reference-item-governed-cue-scene_health'));
    expect(screen.getByTestId('writing-studio-reference-preview')).toHaveTextContent('Scene Health');
    expect(screen.getByTestId('writing-studio-reference-preview')).toHaveTextContent('Give the scene a concrete immediate goal.');
    expect(screen.getByTestId('writing-studio-reference-ownership')).toHaveTextContent('From governed writing cues');
  });

  it('keeps Blueprint-degraded state honest when Blueprint excerpts are unavailable', async () => {
    const { getArtifactDetail, listChildDocuments } = await import('../api/client');
    vi.mocked(getArtifactDetail).mockResolvedValueOnce({ artifact: {} } as never);
    vi.mocked(listChildDocuments).mockResolvedValueOnce({ documents: [], total: 0 } as never);
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    expect(await screen.findByText('No Blueprint excerpts yet. Add section detail in Blueprint when you need reference context here.')).toBeInTheDocument();
    expect(screen.queryByText('Section content will appear here once Blueprint is filled in.')).not.toBeInTheDocument();
  });

  it('restores Blueprint references from legacy seeded artifacts when child documents are absent', async () => {
    const { getArtifacts, getArtifactDetail, listChildDocuments } = await import('../api/client');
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
        return {
          artifact: {
            entries: [{ label: 'Frictional alliance', dynamic: 'Truth first, trust second.' }],
          },
        } as never;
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

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByTestId('reference-item-blueprint:story_structure')).toBeInTheDocument();
    expect(screen.getByTestId('reference-item-blueprint:cast')).toBeInTheDocument();
    expect(screen.queryByText('No Blueprint excerpts yet. Add section detail in Blueprint when you need reference context here.')).not.toBeInTheDocument();
  });

  it('recovers Blueprint references from legacy artifacts even when no spec artifact is resolved', async () => {
    const { getArtifacts, getArtifactDetail, listChildDocuments } = await import('../api/client');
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
        return {
          artifact: {
            entries: [{ label: 'Frictional alliance', dynamic: 'Truth first, trust second.' }],
          },
        } as never;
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

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByTestId('writing-studio-page')).toBeInTheDocument();
    expect(screen.getByTestId('reference-item-blueprint:story_structure')).toBeInTheDocument();
    expect(screen.getByTestId('reference-item-blueprint:cast')).toBeInTheDocument();
    expect(screen.queryByText('Blueprint is required before Writing Studio can open')).not.toBeInTheDocument();
  });

  it('shows an explicit error state when chapter packets fail to load and recovers on retry', async () => {
    const { getChapterPackets } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(getChapterPackets).mockRejectedValueOnce(new Error('Chapter packets unavailable'));

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('Couldn’t load Writing Studio')).toBeInTheDocument();
    expect(screen.getByText(/Retry to restore: chapter packets\./i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Retry' }));

    await waitFor(() => expect(screen.getByTestId('writing-studio-chapter-list')).toBeInTheDocument());
  });

  it('shows an explicit error state when planning materials fail to load and recovers on retry', async () => {
    const { getPlanningGrid } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(getPlanningGrid).mockRejectedValueOnce(new Error('Planning unavailable'));

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('Couldn’t load Writing Studio')).toBeInTheDocument();
    expect(screen.getByText(/Retry to restore: planning materials\./i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Retry' }));

    await waitFor(() => expect(screen.getByTestId('reference-item-chapter-packet:CHPK-1')).toBeInTheDocument());
  });

  it('shows an explicit error state when Blueprint references fail to load and recovers on retry', async () => {
    const { listChildDocuments } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(listChildDocuments).mockRejectedValueOnce(new Error('Child docs unavailable'));

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('Couldn’t load Writing Studio')).toBeInTheDocument();
    expect(screen.getByText(/Retry to restore: Blueprint references\./i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Retry' }));

    await waitFor(() => expect(screen.getByTestId('reference-item-blueprint:story_structure')).toBeInTheDocument());
  });

  it('shows an explicit error state when Blueprint status fails to load and recovers on retry', async () => {
    const { getArtifacts } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(getArtifacts).mockRejectedValueOnce(new Error('Blueprint status unavailable'));

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('Couldn’t load Writing Studio')).toBeInTheDocument();
    expect(screen.getByText(/Retry to restore: Blueprint status\./i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Retry' }));

    await waitFor(() => expect(screen.getByTestId('reference-item-blueprint:story_structure')).toBeInTheDocument());
  });

  it('shows an explicit error state when Blueprint details fail to load and recovers on retry', async () => {
    const { getArtifactDetail } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(getArtifactDetail).mockRejectedValueOnce(new Error('Blueprint details unavailable'));

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('Couldn’t load Writing Studio')).toBeInTheDocument();
    expect(screen.getByText(/Retry to restore: Blueprint details\./i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Retry' }));

    await waitFor(() => expect(screen.getByTestId('reference-item-blueprint:story_structure')).toBeInTheDocument());
  });

  it('blocks Writing Studio if the project Blueprint is missing instead of opening in a degraded state', async () => {
    const { getArtifacts } = await import('../api/client');
    vi.mocked(getArtifacts).mockResolvedValueOnce({ artifacts: [] } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('Blueprint is required before Writing Studio can open')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Blueprint' })).toBeInTheDocument();
    expect(screen.queryByTestId('writing-studio-chapter-list')).not.toBeInTheDocument();
  });

  it('routes chapter-packet dependency gaps to Planning Studio', async () => {
    const { getChapterPackets, getWritingStudioChapters } = await import('../api/client');
    vi.mocked(getChapterPackets).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      spec_id: 'SPEC-001',
      packets: [],
      release_state: { ready: false, approved_count: 0, total_count: 0, blockers: [] },
    } as never);
    vi.mocked(getWritingStudioChapters).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      chapters: [],
    } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('No chapters ready yet')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Planning Studio' })).toBeInTheDocument();
  });

  it('routes chapter-packet dependency gaps to Blueprint when Blueprint is unlocked/required', async () => {
    const { getChapterPackets, getProjectHandoffState, getWritingStudioChapters } = await import('../api/client');
    vi.mocked(getProjectHandoffState).mockResolvedValueOnce({
      spec_locked: false,
      planning_ready: false,
      project_lifecycle: 'blueprint_in_progress',
      draft_ready: false,
      actions: { draft: { allowed: false, reasons: ['Blueprint must be locked before drafting.'] } },
    } as never);
    vi.mocked(getChapterPackets).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      spec_id: 'SPEC-001',
      packets: [],
      release_state: { ready: false, approved_count: 0, total_count: 0, blockers: [] },
    } as never);
    vi.mocked(getWritingStudioChapters).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      chapters: [],
    } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('No chapters ready yet')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Blueprint' })).toBeInTheDocument();
  });

  it('routes chapter-packet dependency gaps to Planning Studio when Blueprint is locked but planning is missing', async () => {
    const { getChapterPackets, getProjectHandoffState, getWritingStudioChapters } = await import('../api/client');
    vi.mocked(getProjectHandoffState).mockResolvedValueOnce({
      spec_locked: true,
      planning_ready: false,
      project_lifecycle: 'planning_in_progress',
      draft_ready: false,
      actions: { draft: { allowed: false, reasons: ['Chapter packets have not been bootstrapped yet.'] } },
      recommended_surfaces: [{ surface: 'planning-studio', label: 'Planning Studio', reason: 'Create chapter packets first.', priority: 1, params: {} }],
    } as never);
    vi.mocked(getChapterPackets).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      spec_id: 'SPEC-001',
      packets: [],
      release_state: { ready: false, approved_count: 0, total_count: 0, blockers: [] },
    } as never);
    vi.mocked(getWritingStudioChapters).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      chapters: [],
    } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('No chapters ready yet')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Planning Studio' })).toBeInTheDocument();
  });
});

// ── Revert safety and state synchronization ──────────────────────────────────────────────────

describe('Writing Studio — revert safety and state synchronization', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.unstubAllGlobals();
    useAppStore.setState({ addToast: addToastMock });
  });

  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  it('disables the revert button while a revert is already in flight, preventing duplicate submission', async () => {
    const { getWritingStudioChapters, revertWritingStudioChapter } = await import('../api/client');
    const deferred = createDeferred<{ ok: boolean }>();
    vi.mocked(revertWritingStudioChapter).mockReturnValueOnce(deferred.promise as never);
    vi.mocked(getWritingStudioChapters).mockResolvedValue(buildDefaultWritingStudioChaptersResponse({
      versions: [{
        version_id: 'CDV-CHPK-1-001',
        manuscript_html: '<p>Version 1 prose</p>',
        source: 'manual_authoring',
        freshness_state: 'fresh',
        created_at: '2026-01-01T00:00:00Z',
        parent_version_id: null,
      }],
      active_version_id: 'CDV-CHPK-1-001',
    }) as never);

    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    await user.click(await screen.findByTestId('writing-studio-open-CHPK-1'));

    // Select the version
    const select = screen.getByRole('combobox');
    await user.selectOptions(select, 'CDV-CHPK-1-001');

    vi.stubGlobal('confirm', vi.fn(() => true));
    await user.click(screen.getByTestId('revert-to-version-btn'));

    // Revert is in flight — button must be disabled immediately
    await waitFor(() => expect(screen.getByTestId('revert-to-version-btn')).toBeDisabled());
    expect(screen.getByTestId('revert-to-version-btn')).toHaveTextContent('Reverting…');

    // Verify only one API call was made despite rapid clicks
    expect(vi.mocked(revertWritingStudioChapter)).toHaveBeenCalledTimes(1);

    deferred.resolve({ ok: true });
    await waitFor(() => expect(screen.getByTestId('revert-to-version-btn')).not.toBeDisabled());
  });

  it('synchronizes local editor state to reverted prose immediately after a successful revert', async () => {
    const { getWritingStudioChapters, revertWritingStudioChapter } = await import('../api/client');
    const revertedProse = '<p>Version 1 prose</p>';
    vi.mocked(revertWritingStudioChapter).mockResolvedValue({ ok: true, chapter: { chapter_id: 'CHPK-1', prose: revertedProse, versions: [], active_version_id: null } } as never);
    vi.mocked(getWritingStudioChapters).mockResolvedValue(buildDefaultWritingStudioChaptersResponse({
      prose: '<p>Current prose</p>',
      versions: [{
        version_id: 'CDV-CHPK-1-001',
        manuscript_html: revertedProse,
        source: 'manual_authoring',
        freshness_state: 'fresh',
        created_at: '2026-01-01T00:00:00Z',
        parent_version_id: null,
      }],
      active_version_id: 'CDV-CHPK-1-001',
    }) as never);

    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    await user.click(await screen.findByTestId('writing-studio-open-CHPK-1'));

    // Verify initial prose is in the editor textarea
    expect(screen.getByDisplayValue('<p>Current prose</p>')).toBeInTheDocument();

    const select = screen.getByRole('combobox');
    await user.selectOptions(select, 'CDV-CHPK-1-001');
    vi.stubGlobal('confirm', vi.fn(() => true));
    await user.click(screen.getByTestId('revert-to-version-btn'));

    // After revert, the editor textarea must reflect the reverted prose and save state must be 'Saved'
    await waitFor(() => expect(screen.getByDisplayValue('<p>Version 1 prose</p>')).toBeInTheDocument());
    await waitFor(() => expect(screen.getByText('Saved')).toBeInTheDocument());
  });
});
