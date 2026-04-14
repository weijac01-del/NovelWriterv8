import { describe, expect, it, vi } from 'vitest';
import { fireEvent, screen } from '@testing-library/react';
import { renderWithProviders } from './utils';
import { CharacterDocumentEditor } from '../components/blueprint/CharacterDocumentEditor';

describe('CharacterDocumentEditor relationship references', () => {
  it('labels relationship input as ID references and persists character_ids', async () => {
    const onChange = vi.fn();

    renderWithProviders(
      <CharacterDocumentEditor
        draft={{
          characters: [],
          relationships: [
            {
              relationship_id: 'REL-001',
              character_ids: ['CHAR-001'],
              label: 'Alliance',
              dynamic: '',
              public_face: '',
              hidden_tension: '',
              constraints: [],
            },
          ],
        }}
        onChange={onChange}
      />,
    );

    expect(screen.getByText(/Character references \(IDs, comma-separated\)/i)).toBeInTheDocument();

    const input = screen.getByLabelText('Relationship character IDs');
    fireEvent.change(input, { target: { value: 'CHAR-007, CHAR-008' } });

    const latestRelationshipsCall = onChange.mock.calls
      .filter((call) => call[0] === 'relationships')
      .at(-1);
    expect(latestRelationshipsCall).toBeTruthy();
    expect(latestRelationshipsCall?.[1][0].character_ids).toEqual(['CHAR-007', 'CHAR-008']);
  });
});
