import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import App from '../App';

describe('app routes', () => {
  it('redirects root route to new run', async () => {
    window.history.pushState({}, '', '/');
    render(<App />);

    expect(await screen.findByText('Start a New Novel Project')).toBeInTheDocument();
  });
});
