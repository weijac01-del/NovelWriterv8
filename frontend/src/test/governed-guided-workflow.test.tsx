/**
 * Tests that the Guided Workflow (GoldenPathPage / LaunchStep) uses governed
 * structure model IDs as values — not labels — and passes the governed asset ID
 * through to the API call.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { GovernedContentProvider } from '../components/governed/GovernedContentProvider';
import { GoldenPathPage } from '../pages/GoldenPathPage';
import type { GovernedSurfaceBundle } from '../types/api';

function makeBundle(
  surface: string,
  items: GovernedSurfaceBundle['items'],
): GovernedSurfaceBundle {
  return {
    bundle_id: `${surface}-bundle`,
    surface,
    schema_version: 'content.runtime-bundle.v1',
    description: `${surface} test bundle`,
    compactness_model: {},
    items,
  };
}

// Mock API client
vi.mock('../api/client', () => ({
  createGoldenPathRun: vi.fn(),
  getGoldenPathRun: vi.fn(),
  greenlightGoldenPathConcept: vi.fn(),
  lockAndContinueGoldenPath: vi.fn(),
  getGovernanceExportReadiness: vi.fn(),
  getProjectHandoffState: vi.fn(),
  getExportCenter: vi.fn(),
  getWorkflowState: vi.fn(),
  getGovernedSurfaceBundle: vi.fn(),
  getGovernedFrameworkRegistry: vi.fn(),
}));

import { createGoldenPathRun } from '../api/client';

const mockCreateRun = vi.mocked(createGoldenPathRun);

function createDeferred<T>() {
  let resolve: (value: T | PromiseLike<T>) => void = () => {};
  const promise = new Promise<T>((res) => {
    resolve = res;
  });
  return { promise, resolve };
}

// Governed guided_workflow bundle with two structure models
const GUIDED_WORKFLOW_BUNDLE: GovernedSurfaceBundle = makeBundle('guided_workflow', [
    {
      asset_id: 'save_the_cat',
      family: 'structure_models',
      subfamily: '',
      kind: 'structure_model',
      label: 'Save the Cat',
      summary: 'Blake Snyder beat sheet for commercial fiction',
      visibility: 'support_visible',
      runtime_roles: ['structure_model'],
      source_asset_path: 'content/test/save_the_cat.json',
      data: { stage_labels: ['Opening Image', 'Theme Stated', 'Catalyst'] },
    },
    {
      asset_id: 'hero_journey',
      family: 'structure_models',
      subfamily: '',
      kind: 'structure_model',
      label: "Hero's Journey",
      summary: "Campbell's monomyth",
      visibility: 'support_visible',
      runtime_roles: ['structure_model'],
      source_asset_path: 'content/test/hero_journey.json',
      data: { stage_labels: ['Ordinary World', 'Call to Adventure'] },
    },
    {
      asset_id: 'custom',
      family: 'structure_models',
      subfamily: '',
      kind: 'structure_model',
      label: 'Custom / Freeform',
      summary: 'No prescribed scaffold.',
      visibility: 'support_visible',
      runtime_roles: ['structure_model'],
      source_asset_path: 'content/test/custom.json',
      data: { stage_labels: [] },
    },
    {
      asset_id: 'chapter_24',
      family: 'structure_models',
      subfamily: '',
      kind: 'structure_model',
      label: '24-Chapter / 25-Beat Commercial Spine',
      summary: 'Commercial chapter scaffold.',
      visibility: 'support_visible',
      runtime_roles: ['structure_model'],
      source_asset_path: 'content/test/chapter_24.json',
      data: { stage_labels: ['Really Bad Day'] },
    },
  ]);

const EMPTY_BUNDLE: GovernedSurfaceBundle = makeBundle('blueprint', []);

function mockFetchWithBundle(bundleMap: Record<string, GovernedSurfaceBundle | null>) {
  vi.stubGlobal('fetch', vi.fn((url: string) => {
    const surface = (url as string).split('/').pop() ?? '';
    const bundle = bundleMap[surface];
    if (bundle === null) {
      return Promise.resolve({ ok: false, status: 404, statusText: 'Not Found', json: () => Promise.resolve({}) });
    }
    if (bundle) {
      return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(bundle) });
    }
    return Promise.resolve({ ok: false, status: 404, statusText: 'Not Found', json: () => Promise.resolve({}) });
  }));
}

function renderLaunchStep(initialEntries: string[] = ['/new-run']) {
  return renderWithProviders(
    <GovernedContentProvider>
      <GoldenPathPage />
    </GovernedContentProvider>,
    initialEntries,
  );
}

describe('Guided Workflow — governed structure model ID-first', () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
    mockCreateRun.mockResolvedValue({
      run_id: 'RUN-001',
      status: 'awaiting_concept_greenlight',
      created_at: '2026-01-01',
      updated_at: '2026-01-01',
      input: {},
      stages: [],
      concept_candidates: [],
      auto_selected_concept_id: null,
      selected_concept_id: null,
      artifact_ids: [],
      spec_id: null,
      spec_locked: false,
      qa_passed: null,
      revision_applied: false,
      error: null,
      success: false,
    } as never);
  });

  it('shows governed structure model labels in the dropdown', async () => {
    mockFetchWithBundle({
      guided_workflow: GUIDED_WORKFLOW_BUNDLE,
      blueprint: EMPTY_BUNDLE,
      planning_studio: EMPTY_BUNDLE,
      writing_studio: EMPTY_BUNDLE,
      reference_panels: EMPTY_BUNDLE,
    });

    renderLaunchStep();

    // Wait for governed bundle to load and populate select
    await waitFor(() => {
      const option = screen.queryByRole('option', { name: 'Save the Cat' });
      expect(option).toBeInTheDocument();
    });

    const heroOption = screen.getByRole('option', { name: "Hero's Journey" });
    expect(heroOption).toBeInTheDocument();
  });

  it('uses governed asset ID as option value, not label', async () => {
    mockFetchWithBundle({
      guided_workflow: GUIDED_WORKFLOW_BUNDLE,
      blueprint: EMPTY_BUNDLE,
      planning_studio: EMPTY_BUNDLE,
      writing_studio: EMPTY_BUNDLE,
      reference_panels: EMPTY_BUNDLE,
    });

    renderLaunchStep();

    await waitFor(() => {
      expect(screen.queryByRole('option', { name: 'Save the Cat' })).toBeInTheDocument();
    });

    const saveTheCatOption = screen.getByRole('option', { name: 'Save the Cat' }) as HTMLOptionElement;
    // The value MUST be the governed asset ID, not the display label
    expect(saveTheCatOption.value).toBe('save_the_cat');

    const heroOption = screen.getByRole('option', { name: "Hero's Journey" }) as HTMLOptionElement;
    expect(heroOption.value).toBe('hero_journey');
  });

  it('passes structure_model_id (governed ID) to createGoldenPathRun', async () => {
    mockFetchWithBundle({
      guided_workflow: GUIDED_WORKFLOW_BUNDLE,
      blueprint: EMPTY_BUNDLE,
      planning_studio: EMPTY_BUNDLE,
      writing_studio: EMPTY_BUNDLE,
      reference_panels: EMPTY_BUNDLE,
    });

    const user = userEvent.setup();
    renderLaunchStep();

    // Wait for governed models to populate
    await waitFor(() => {
      expect(screen.queryByRole('option', { name: 'Save the Cat' })).toBeInTheDocument();
    });

    // Fill in project name (label is "Working Title")
    const titleInput = screen.getByRole('textbox', { name: /working title/i });
    await user.clear(titleInput);
    await user.type(titleInput, 'Governed Test Project');

    // Select "Hero's Journey" from the structure model dropdown
    const select = screen.getByRole('combobox', { name: /story structure model/i });
    await user.selectOptions(select, "Hero's Journey");

    // Submit (button text includes emoji: "🚀 Start guided setup")
    const submitBtn = screen.getByRole('button', { name: /start guided setup/i });
    await user.click(submitBtn);

    await waitFor(() => {
      expect(mockCreateRun).toHaveBeenCalledWith(
        expect.objectContaining({
          structure_model_id: 'hero_journey',
        }),
      );
    });
  });

  it('falls back to hardcoded options when no governed bundle available', async () => {
    // All bundles return 404
    mockFetchWithBundle({});

    renderLaunchStep();

    await waitFor(() => {
      // Fallback options should appear
      expect(screen.queryByRole('option', { name: 'Save the Cat' })).toBeInTheDocument();
    });

    const fallbackOption = screen.getByRole('option', { name: 'Save the Cat' }) as HTMLOptionElement;
    // Fallback uses governed IDs too (save_the_cat not save-the-cat)
    expect(fallbackOption.value).toBe('save_the_cat');
  });

  it('degraded mode includes chapter_24 and seven_basic_plots fallback options', async () => {
    mockFetchWithBundle({});

    renderLaunchStep();

    await waitFor(() => {
      expect(screen.queryByRole('option', { name: 'Save the Cat' })).toBeInTheDocument();
    });

    const chapter24Option = screen.getByRole('option', { name: '24-Chapter / 25-Beat Commercial Spine' }) as HTMLOptionElement;
    expect(chapter24Option.value).toBe('chapter_24');

    const sevenPlotsOption = screen.getByRole('option', { name: 'Seven Basic Plots' }) as HTMLOptionElement;
    expect(sevenPlotsOption.value).toBe('seven_basic_plots');
  });

  it('shows chapter_24 preselected in degraded mode when URL seeds chapter_24', async () => {
    mockFetchWithBundle({});

    renderLaunchStep(['/new-run?structure=chapter_24']);

    await waitFor(() => {
      expect(screen.getByRole('combobox', { name: /story structure model/i })).toHaveValue('chapter_24');
    });
  });

  it('shows chapter_24 preselected in degraded mode when URL seeds legacy 4-act alias', async () => {
    mockFetchWithBundle({});

    renderLaunchStep(['/new-run?structure=4-act']);

    await waitFor(() => {
      expect(screen.getByRole('combobox', { name: /story structure model/i })).toHaveValue('chapter_24');
    });
  });

  it('normalizes legacy structure aliases from old URLs before seeding the select', async () => {
    mockFetchWithBundle({
      guided_workflow: GUIDED_WORKFLOW_BUNDLE,
      blueprint: EMPTY_BUNDLE,
      planning_studio: EMPTY_BUNDLE,
      writing_studio: EMPTY_BUNDLE,
      reference_panels: EMPTY_BUNDLE,
    });

    renderLaunchStep(['/new-run?structure=save-the-cat']);

    await waitFor(() => {
      expect(screen.getByRole('combobox', { name: /story structure model/i })).toHaveValue('save_the_cat');
    });
  });

  it('normalizes Hero’s Journey apostrophe variants from old URLs', async () => {
    mockFetchWithBundle({
      guided_workflow: GUIDED_WORKFLOW_BUNDLE,
      blueprint: EMPTY_BUNDLE,
      planning_studio: EMPTY_BUNDLE,
      writing_studio: EMPTY_BUNDLE,
      reference_panels: EMPTY_BUNDLE,
    });

    renderLaunchStep(['/new-run?structure=Hero%E2%80%99s%20Journey']);

    await waitFor(() => {
      expect(screen.getByRole('combobox', { name: /story structure model/i })).toHaveValue('hero_journey');
    });
  });

  it('normalizes legacy setup labels into governed IDs before launch render', async () => {
    mockFetchWithBundle({
      guided_workflow: GUIDED_WORKFLOW_BUNDLE,
      blueprint: EMPTY_BUNDLE,
      planning_studio: EMPTY_BUNDLE,
      writing_studio: EMPTY_BUNDLE,
      reference_panels: EMPTY_BUNDLE,
    });

    renderLaunchStep(['/new-run?structure=Three-Act%20Structure']);

    await waitFor(() => {
      expect(screen.getByRole('combobox', { name: /story structure model/i })).toHaveValue('custom');
    });
  });

  it('hydrates a late normalized governed value after async bundle arrival', async () => {
    const guidedWorkflowDeferred = createDeferred<{
      ok: boolean;
      status: number;
      json: () => Promise<GovernedSurfaceBundle>;
    }>();
    vi.stubGlobal('fetch', vi.fn((url: string) => {
      const surface = (url as string).split('/').pop() ?? '';
      if (surface === 'guided_workflow') return guidedWorkflowDeferred.promise;
      return Promise.resolve({
        ok: true,
        status: 200,
        json: () => Promise.resolve(makeBundle(surface, [])),
      });
    }));

    renderLaunchStep(['/new-run?structure=Locked%20Room%20Mystery']);

    const select = screen.getByRole('combobox', { name: /story structure model/i });
    expect(select).toHaveValue('');

    guidedWorkflowDeferred.resolve({
      ok: true,
      status: 200,
      json: () => Promise.resolve(makeBundle('guided_workflow', [
        ...GUIDED_WORKFLOW_BUNDLE.items,
        {
          asset_id: 'locked_room_mystery',
          family: 'structure_models',
          subfamily: '',
          kind: 'structure_model',
          label: 'Locked Room Mystery',
          summary: 'A mystery-first governed option used to test async hydration.',
          visibility: 'support_visible',
          runtime_roles: ['structure_model'],
          source_asset_path: 'content/test/locked_room_mystery.json',
          data: { stage_labels: [] },
        },
      ])),
    });

    await waitFor(() => {
      expect(screen.getByRole('combobox', { name: /story structure model/i })).toHaveValue('locked_room_mystery');
    });
  });

  it('preserves a manual user selection when async hydration resolves later', async () => {
    const guidedWorkflowDeferred = createDeferred<{
      ok: boolean;
      status: number;
      json: () => Promise<GovernedSurfaceBundle>;
    }>();
    vi.stubGlobal('fetch', vi.fn((url: string) => {
      const surface = (url as string).split('/').pop() ?? '';
      if (surface === 'guided_workflow') return guidedWorkflowDeferred.promise;
      return Promise.resolve({
        ok: true,
        status: 200,
        json: () => Promise.resolve(makeBundle(surface, [])),
      });
    }));

    const user = userEvent.setup();
    renderLaunchStep(['/new-run?structure=Locked%20Room%20Mystery']);

    const select = screen.getByRole('combobox', { name: /story structure model/i });
    await user.selectOptions(select, 'hero_journey');
    expect(select).toHaveValue('hero_journey');

    guidedWorkflowDeferred.resolve({
      ok: true,
      status: 200,
      json: () => Promise.resolve(makeBundle('guided_workflow', [
        ...GUIDED_WORKFLOW_BUNDLE.items,
        {
          asset_id: 'locked_room_mystery',
          family: 'structure_models',
          subfamily: '',
          kind: 'structure_model',
          label: 'Locked Room Mystery',
          summary: 'A mystery-first governed option used to test async hydration.',
          visibility: 'support_visible',
          runtime_roles: ['structure_model'],
          source_asset_path: 'content/test/locked_room_mystery.json',
          data: { stage_labels: [] },
        },
      ])),
    });

    await waitFor(() => {
      expect(screen.getByRole('option', { name: 'Locked Room Mystery' })).toBeInTheDocument();
    });
    expect(screen.getByRole('combobox', { name: /story structure model/i })).toHaveValue('hero_journey');
  });
});
