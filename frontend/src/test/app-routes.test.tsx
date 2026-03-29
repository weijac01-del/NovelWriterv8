import { describe, it, expect } from 'vitest';
import { Routes, Route, MemoryRouter } from 'react-router-dom';
import { render, screen } from '@testing-library/react';
import { AppLayout } from '../components/layout/AppLayout';

describe('route shell', () => {
  it('renders application layout navigation', () => {
    render(
      <MemoryRouter initialEntries={['/artifacts']}>
        <Routes>
          <Route element={<AppLayout />}>
            <Route path="/artifacts" element={<div>Artifacts Route</div>} />
          </Route>
        </Routes>
      </MemoryRouter>,
    );

    expect(screen.getByText('NovelWriter')).toBeInTheDocument();
    expect(screen.getByText('Artifacts Route')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('Search documents and workflows…')).toBeInTheDocument();
  });
});
