import { describe, expect, it, beforeEach } from 'vitest';
import { screen } from '@testing-library/react';
import ModeIndicator from '../components/shared/ModeIndicator';
import { useModeStore, getFallbackPolicy } from '../store/modeStore';
import { renderWithProviders } from './utils';

describe('ModeIndicator', () => {
  beforeEach(() => {
    useModeStore.getState().resetMode();
  });

  it('renders compact hybrid badge from store default', () => {
    useModeStore.getState().setMode('hybrid');
    renderWithProviders(<ModeIndicator compact />);
    expect(screen.getByRole('status')).toHaveTextContent('Hybrid');
    expect(screen.getByRole('status')).toHaveAttribute('aria-label', 'Workflow mode: Hybrid');
  });

  it('renders compact quick_draft badge with amber styling', () => {
    useModeStore.getState().setMode('quick_draft');
    renderWithProviders(<ModeIndicator compact />);
    expect(screen.getByRole('status')).toHaveTextContent('Quick Draft');
  });

  it('uses mode prop override instead of store', () => {
    useModeStore.getState().setMode('hybrid');
    renderWithProviders(<ModeIndicator mode="quick_draft" compact />);
    expect(screen.getByRole('status')).toHaveTextContent('Quick Draft');
  });

  it('renders full indicator with note when showNote is true', () => {
    useModeStore.getState().setMode('hybrid', getFallbackPolicy('hybrid'));
    renderWithProviders(<ModeIndicator showNote />);
    expect(screen.getByRole('status')).toHaveTextContent('Hybrid');
    expect(screen.getByText('(default)')).toBeInTheDocument();
    // Should show a description note
    expect(screen.getByText(/Balanced governance/)).toBeInTheDocument();
  });

  it('renders a Change button when onRequestTransition is provided', () => {
    useModeStore.getState().setMode('hybrid');
    const mockFn = () => {};
    renderWithProviders(<ModeIndicator onRequestTransition={mockFn} />);
    expect(screen.getByRole('button', { name: /Change workflow mode/ })).toBeInTheDocument();
  });

  it('does not render Change button when onRequestTransition is not provided', () => {
    useModeStore.getState().setMode('hybrid');
    renderWithProviders(<ModeIndicator />);
    expect(screen.queryByRole('button', { name: /Change workflow mode/ })).not.toBeInTheDocument();
  });

  it('renders deferred mode label without coercing to hybrid', () => {
    useModeStore.getState().setMode('heavy_outliner');
    renderWithProviders(<ModeIndicator compact />);
    expect(screen.getByRole('status')).toHaveTextContent('Heavy Outliner');
  });

  it('shows deferred badge styling for unsupported mode prop', () => {
    renderWithProviders(<ModeIndicator mode="heavy_outliner" />);
    expect(screen.getByRole('status')).toHaveTextContent('Heavy Outliner');
    expect(screen.getByText(/deferred/i)).toBeInTheDocument();
  });

  it('uses raw unsupported mode in note/tooltip path instead of coercing to hybrid note', () => {
    renderWithProviders(<ModeIndicator mode="experimental_mode" showNote />);
    expect(screen.getByRole('status')).toHaveTextContent('Experimental Mode');
    expect(screen.getByText(/Experimental Mode changes defaults/i)).toBeInTheDocument();
    expect(screen.getByRole('status')).toBeInTheDocument();
  });
});
