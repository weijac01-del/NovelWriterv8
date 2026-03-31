/**
 * Tests for GovernancePanel component rendering.
 */

import { describe, it, expect, beforeEach, vi, type Mock } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { renderWithProviders, DEFAULT_TEST_PROJECT } from './utils';
import { GovernancePanel } from '../components/shared/GovernancePanel';
import type { GovernanceProjectSummary } from '../types/api';

// Mock the api client
vi.mock('../api/client', async (importOriginal) => {
  const actual = await importOriginal() as Record<string, unknown>;
  return {
    ...actual,
    getGovernanceSummary: vi.fn(),
    getGovernanceImpactReports: vi.fn(),
    getGovernanceReconcileRecords: vi.fn(),
    getGovernanceExportReadiness: vi.fn(),
  };
});

import {
  getGovernanceSummary,
  getGovernanceImpactReports,
  getGovernanceReconcileRecords,
  getGovernanceExportReadiness,
} from '../api/client';

const mockSummary: GovernanceProjectSummary = {
  project_id: 'PROJ-001',
  document_id: null,
  total_dependencies: 5,
  stale_count: 2,
  impacted_count: 1,
  conflicting_count: 0,
  blocking_count: 1,
  warning_count: 2,
  informational_count: 1,
  unresolved_reconcile_count: 3,
  open_impact_reports: 1,
  export_blocked: true,
  draft_blocked: true,
  lock_blocked: true,
  next_actions: ['Reconcile 2 stale documents', 'Resolve 1 blocking impact before export'],
  last_evaluated: '2026-01-01T00:00:00Z',
};

describe('GovernancePanel', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders compact summary badges when compact=true', async () => {
    (getGovernanceSummary as Mock).mockResolvedValue(mockSummary);

    renderWithProviders(
      <GovernancePanel projectId="PROJ-001" compact />,
      ['/'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => {
      expect(screen.getByTestId('governance-panel-compact')).toBeTruthy();
    });

    expect(screen.getByText('1 Blocker')).toBeTruthy();
    expect(screen.getByText('2 Warnings')).toBeTruthy();
    expect(screen.getByText('3 Reconcile Pending')).toBeTruthy();
    expect(screen.getByText('Export Blocked')).toBeTruthy();
  });

  it('renders full governance panel when compact=false', async () => {
    (getGovernanceSummary as Mock).mockResolvedValue(mockSummary);
    (getGovernanceImpactReports as Mock).mockResolvedValue([]);
    (getGovernanceReconcileRecords as Mock).mockResolvedValue([]);
    (getGovernanceExportReadiness as Mock).mockResolvedValue({ ready: false, blocking_reasons: ['test'] });

    renderWithProviders(
      <GovernancePanel projectId="PROJ-001" />,
      ['/'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => {
      expect(screen.getByTestId('governance-panel')).toBeTruthy();
    });

    // Next actions should be visible
    expect(screen.getByText('What to Do Next')).toBeTruthy();
    expect(screen.getByText('Reconcile 2 stale documents')).toBeTruthy();
  });

  it('renders nothing when summary is empty/no data', async () => {
    (getGovernanceSummary as Mock).mockResolvedValue({
      ...mockSummary,
      total_dependencies: 0,
      blocking_count: 0,
      warning_count: 0,
      unresolved_reconcile_count: 0,
      export_blocked: false,
    });

    const { container } = renderWithProviders(
      <GovernancePanel projectId="PROJ-001" compact />,
      ['/'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => {
      // Compact view with no issues renders nothing visible
      expect(container.querySelector('[data-testid="governance-panel-compact"]')).toBeNull();
    });
  });

  it('shows Governance OK badge when dependencies exist but no issues', async () => {
    (getGovernanceSummary as Mock).mockResolvedValue({
      ...mockSummary,
      blocking_count: 0,
      warning_count: 0,
      unresolved_reconcile_count: 0,
      export_blocked: false,
    });

    renderWithProviders(
      <GovernancePanel projectId="PROJ-001" compact />,
      ['/'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => {
      expect(screen.getByText('Governance OK')).toBeTruthy();
    });
  });
});
