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

// Governed guided_workflow bundle with two structure models
const GUIDED_WORKFLOW_BUNDLE: GovernedSurfaceBundle = {
  surface: 'guided_workflow',
  generated_at: '2026-01-01T00:00:00Z',
  items: [
    {
      asset_id: 'save_the_cat',
      family: 'structure_models',
      subfamily: '',
      kind: 'structure_model',
      label: 'Save the Cat',
      summary: 'Blake Snyder beat sheet for commercial fiction',
      data: { stage_labels: ['Opening Image', 'Theme Stated', 'Catalyst'] },
    },
    {
      asset_id: 'hero_journey',
      family: 'structure_models',
      subfamily: '',
      kind: 'structure_model',
      label: "Hero's Journey",
      summary: "Campbell's monomyth",
      data: { stage_labels: ['Ordinary World', 'Call to Adventure'] },
    },
  ],
};

const EMPTY_BUNDLE: GovernedSurfaceBundle = {
  surface: 'blueprint',
  generated_at: '2026-01-01T00:00:00Z',
  items: [],
};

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

function renderLaunchStep() {
  return renderWithProviders(
    <GovernedContentProvider>
      <GoldenPathPage />
    </GovernedContentProvider>,
    ['/new-run'],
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
});
