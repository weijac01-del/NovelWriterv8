import { describe, it, expect, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';

import { WorkflowContextRail } from '../components/shared/WorkflowContextRail';
import ModeIndicator from '../components/shared/ModeIndicator';
import { useModeStore } from '../store/modeStore';
import { DEFAULT_TEST_PROJECT, renderWithProviders } from './utils';

describe('WorkflowContextRail', () => {
  beforeEach(() => {
    localStorage.clear();
    useModeStore.getState().resetMode();
  });

  it('keeps rail and compact badge consistent for deferred/unsupported mode display', async () => {
    renderWithProviders(
      <>
        <WorkflowContextRail />
        <ModeIndicator compact />
      </>,
      ['/runs'],
      { project: DEFAULT_TEST_PROJECT },
    );

    useModeStore.setState({
      storedMode: 'heavy_outliner' as never,
      effectiveMode: 'hybrid',
      policy: null,
      hydrated: true,
    });

    await waitFor(() => {
      expect(screen.getAllByText('Heavy Outliner').length).toBeGreaterThanOrEqual(2);
    });
  });
});
