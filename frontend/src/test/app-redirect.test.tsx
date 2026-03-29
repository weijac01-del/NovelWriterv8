import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import App from '../App';

describe('app routes', () => {
  it('redirects root route to project overview (hybrid default)', async () => {
    window.history.pushState({}, '', '/');
    render(<App />);

    expect(await screen.findByRole('heading', { name: 'Project Overview' })).toBeInTheDocument();
  });
});
