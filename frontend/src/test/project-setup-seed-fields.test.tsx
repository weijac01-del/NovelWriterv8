import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { ProjectSetupPage } from '../pages/ProjectSetupPage';
import { createProject } from '../api/client';

vi.mock('../api/client', () => ({
  createProject: vi.fn(),
}));

const mockNavigate = vi.fn();

vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual<typeof import('react-router-dom')>('react-router-dom');
  return {
    ...actual,
    useNavigate: () => mockNavigate,
  };
});

describe('ProjectSetupPage seed fields', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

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

  it('navigates to /blueprint after project creation (not /new-run)', async () => {
    vi.mocked(createProject).mockResolvedValue({
      project_id: 'PROJ-001',
      title: 'My Novel',
      status: 'draft',
      workflow_mode: 'hybrid',
      created_at: '2026-01-01T00:00:00Z',
      updated_at: '2026-01-01T00:00:00Z',
    } as never);

    const user = userEvent.setup();
    renderWithProviders(<ProjectSetupPage />);

    await user.type(screen.getByPlaceholderText(/The Last Cartographer/), 'My Novel');
    await user.selectOptions(screen.getByRole('combobox', { name: /Genre/i }), 'Fantasy');
    await user.clear(screen.getByPlaceholderText('e.g., 25'));
    await user.type(screen.getByPlaceholderText('e.g., 25'), '24');
    await user.clear(screen.getByPlaceholderText('e.g., 80000'));
    await user.type(screen.getByPlaceholderText('e.g., 80000'), '90000');
    await user.selectOptions(screen.getByRole('combobox', { name: /Story structure model/i }), 'Three-Act Structure');
    await user.type(screen.getByPlaceholderText(/one-sentence description/), 'A mapmaker must outrun an empire.');
    await user.click(screen.getByRole('button', { name: /Create Project/i }));

    expect(createProject).toHaveBeenCalledWith({
      title: 'My Novel',
      workflow_mode: 'hybrid',
      context: {
        genre: 'Fantasy',
        target_chapters: '24',
        target_word_count: '90000',
        structure_model: 'Three-Act Structure',
        premise: 'A mapmaker must outrun an empire.',
      },
    });
    // After creation, should navigate to Blueprint (not /new-run)
    await waitFor(() => {
      expect(mockNavigate).toHaveBeenCalledWith(
        '/blueprint?project_id=PROJ-001',
      );
    });
    expect(mockNavigate).not.toHaveBeenCalledWith(
      expect.stringContaining('/new-run'),
    );
  });
});
