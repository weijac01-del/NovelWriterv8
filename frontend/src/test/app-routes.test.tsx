import { describe, it, expect } from 'vitest';
import { Routes, Route } from 'react-router-dom';
import { screen } from '@testing-library/react';
import { AppLayout } from '../components/layout/AppLayout';
import { DEFAULT_TEST_PROJECT, renderWithProviders } from './utils';

describe('route shell', () => {
  it('renders application layout navigation', () => {
    renderWithProviders(
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/artifacts" element={<div>Artifacts Route</div>} />
        </Route>
      </Routes>,
      ['/artifacts'],
      { project: DEFAULT_TEST_PROJECT },
    );

    expect(screen.getByText('NovelWriter')).toBeInTheDocument();
    expect(screen.getByText('Artifacts Route')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('Search across projects, runs, and documents…')).toBeInTheDocument();
  });

  it('redirects project-facing routes to project selection when there is no active project', () => {
    renderWithProviders(
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/projects" element={<div>Project Selection Route</div>} />
          <Route path="/artifacts" element={<div>Artifacts Route</div>} />
        </Route>
      </Routes>,
      ['/artifacts?tab=latest'],
      { project: null },
    );

    expect(screen.getByText('Project Selection Route')).toBeInTheDocument();
    expect(screen.queryByText('Artifacts Route')).not.toBeInTheDocument();
    expect(screen.getByTestId('project-gate-notice')).toHaveTextContent('Select or create project first.');
  });
});
