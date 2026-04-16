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

  it('renders with dialog role and accessible title when open', () => {
    useModeStore.getState().setMode('hybrid');

    renderWithProviders(
      <ModeTransitionDialog open onClose={vi.fn()} onConfirm={vi.fn()} />,
    );

    const dialog = screen.getByRole('dialog');
    expect(dialog).toBeInTheDocument();

    const titleId = dialog.getAttribute('aria-labelledby');
    expect(titleId).toBeTruthy();
    const titleEl = document.getElementById(titleId!);
    expect(titleEl).toHaveTextContent('Change Workflow Mode');
  });

  it('does not render dialog content when closed', () => {
    useModeStore.getState().setMode('hybrid');

    renderWithProviders(
      <ModeTransitionDialog open={false} onClose={vi.fn()} onConfirm={vi.fn()} />,
    );

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    expect(screen.queryByText('Change Workflow Mode')).not.toBeInTheDocument();
  });

  it('exposes proper description semantics', () => {
    useModeStore.getState().setMode('hybrid');

    renderWithProviders(
      <ModeTransitionDialog open onClose={vi.fn()} onConfirm={vi.fn()} />,
    );

    const dialog = screen.getByRole('dialog');
    const descId = dialog.getAttribute('aria-describedby');
    expect(descId).toBeTruthy();
    const descEl = document.getElementById(descId!);
    expect(descEl).toHaveTextContent(/governance posture/);
  });

  it('triggers close callback when Cancel is clicked', async () => {
    const user = userEvent.setup();
    const onClose = vi.fn();
    useModeStore.getState().setMode('hybrid');

    renderWithProviders(
      <ModeTransitionDialog open onClose={onClose} onConfirm={vi.fn()} />,
    );

    await user.click(screen.getByRole('button', { name: 'Cancel' }));
    expect(onClose).toHaveBeenCalledOnce();
  });

  it('triggers close callback when Escape is pressed', async () => {
    const user = userEvent.setup();
    const onClose = vi.fn();
    useModeStore.getState().setMode('hybrid');

    renderWithProviders(
      <ModeTransitionDialog open onClose={onClose} onConfirm={vi.fn()} />,
    );

    await user.keyboard('{Escape}');
    expect(onClose).toHaveBeenCalled();
  });
});
