import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import ModeTransitionDialog from '../components/shared/ModeTransitionDialog';
import { useModeStore } from '../store/modeStore';

describe('ModeTransitionDialog', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    useModeStore.getState().resetMode();
  });

  it('shows concrete before/after effect rows for mode transitions', async () => {
    const user = userEvent.setup();
    useModeStore.getState().setMode('hybrid');
    const onConfirm = vi.fn();

    renderWithProviders(
      <ModeTransitionDialog
        open
        onClose={vi.fn()}
        onConfirm={onConfirm}
      />,
    );

    expect(screen.getByText('Gate strictness')).toBeInTheDocument();
    expect(screen.getByText('Review expectations')).toBeInTheDocument();
    expect(screen.getByText('Lock posture')).toBeInTheDocument();
    expect(screen.getByText('Progression rules')).toBeInTheDocument();
    expect(screen.getByText(/After \(Quick Draft\)/)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /Switch to Quick Draft/i }));
    expect(onConfirm).toHaveBeenCalledWith('quick_draft');
  });
});
