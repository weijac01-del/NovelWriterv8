import { describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { ProjectSetupPage } from '../pages/ProjectSetupPage';

vi.mock('../api/client', () => ({
  createProject: vi.fn(),
}));

describe('ProjectSetupPage seed fields', () => {
  it('renders all seed input fields', () => {
    renderWithProviders(<ProjectSetupPage />);

    // Working title
    expect(screen.getByPlaceholderText(/The Last Cartographer/)).toBeInTheDocument();
    // Genre dropdown
    expect(screen.getByText(/Select a genre/)).toBeInTheDocument();
    // Target chapter count
    expect(screen.getByPlaceholderText('e.g., 25')).toBeInTheDocument();
    // Target word count
    expect(screen.getByPlaceholderText('e.g., 80000')).toBeInTheDocument();
    // Structure model dropdown
    expect(screen.getByText(/Select a framework/)).toBeInTheDocument();
    // Short premise textarea
    expect(screen.getByPlaceholderText(/one-sentence description/)).toBeInTheDocument();
    // Mode cards
    expect(screen.getByText('Guided & Flexible')).toBeInTheDocument();
    expect(screen.getByText('Fast & Focused')).toBeInTheDocument();
  });

  it('disables submit until title is entered', async () => {
    const user = userEvent.setup();
    renderWithProviders(<ProjectSetupPage />);

    const submitBtn = screen.getByRole('button', { name: /Create Project/ });
    expect(submitBtn).toBeDisabled();

    const titleInput = screen.getByPlaceholderText(/The Last Cartographer/);
    await user.type(titleInput, 'My Novel');
    expect(submitBtn).toBeEnabled();
  });

  it('shows mode effects when a mode card is selected', async () => {
    renderWithProviders(<ProjectSetupPage />);

    // Hybrid is selected by default, so its effects should be visible
    expect(screen.getByText(/Blueprint can be edited after locking/)).toBeInTheDocument();
    expect(screen.getByText(/Stale documents show warnings/)).toBeInTheDocument();
  });
});
