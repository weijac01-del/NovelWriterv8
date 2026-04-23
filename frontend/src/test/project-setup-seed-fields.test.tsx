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

  it('renders all seed input fields', async () => {
    renderWithProviders(<ProjectSetupPage />);

    // Working title
    expect(screen.getByPlaceholderText(/The Last Cartographer/)).toBeInTheDocument();
    // Optional fields are hidden until expanded
    expect(screen.getByRole('button', { name: /customize setup/i })).toBeInTheDocument();
    expect(screen.queryByText(/Select a genre/)).not.toBeInTheDocument();

    await userEvent.setup().click(screen.getByRole('button', { name: /customize setup/i }));
    // Genre dropdown
    expect(screen.getByText(/Select a genre/)).toBeInTheDocument();
    // Target chapter count
    expect(screen.getByPlaceholderText('e.g., 25')).toBeInTheDocument();
    // Target word count
    expect(screen.getByPlaceholderText('e.g., 80000')).toBeInTheDocument();
    // Structure model dropdown
    expect(screen.getByText(/Select a framework/)).toBeInTheDocument();
    // Short premise textarea
    expect(screen.getByPlaceholderText(/One sentence about your novel's core conflict/)).toBeInTheDocument();
    // Mode cards
    expect(screen.getByText('Hybrid')).toBeInTheDocument();
    expect(screen.getByText('Quick Draft')).toBeInTheDocument();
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

  it('shows practical mode descriptions for Hybrid and Quick Draft', async () => {
    renderWithProviders(<ProjectSetupPage />);

    expect(screen.getByText(/Work through each stage with structured guidance/i)).toBeInTheDocument();
    expect(screen.getByText(/After Blueprint setup, go straight to chapter drafting/i)).toBeInTheDocument();
    // Detail lines
    expect(screen.getByText(/Best when you want full structure/i)).toBeInTheDocument();
    expect(screen.getByText(/Best when you already know your story/i)).toBeInTheDocument();
  });

  it('renders each mode card exactly once — no duplicate render loop', () => {
    renderWithProviders(<ProjectSetupPage />);
    // Pre-fix: two MODE_OPTIONS.map() blocks produced 4 cards (Hybrid × 2, Quick Draft × 2).
    // Post-fix: a single map produces exactly one card per mode.
    expect(screen.getAllByText('Hybrid')).toHaveLength(1);
    expect(screen.getAllByText('Quick Draft')).toHaveLength(1);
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
    await user.click(screen.getByRole('button', { name: /customize setup/i }));
    await user.selectOptions(screen.getByRole('combobox', { name: /Genre/i }), 'Fantasy');
    await user.clear(screen.getByPlaceholderText('e.g., 25'));
    await user.type(screen.getByPlaceholderText('e.g., 25'), '24');
    await user.clear(screen.getByPlaceholderText('e.g., 80000'));
    await user.type(screen.getByPlaceholderText('e.g., 80000'), '90000');
    await user.selectOptions(screen.getByRole('combobox', { name: /Story structure model/i }), 'Three-Act Structure');
    await user.type(screen.getByPlaceholderText(/One sentence about your novel's core conflict/), 'A mapmaker must outrun an empire.');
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
