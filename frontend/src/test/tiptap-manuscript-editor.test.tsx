import { describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { TiptapManuscriptEditor } from '../components/editor/TiptapManuscriptEditor';

function getEditorSurface() {
  const editorSurface = document.querySelector('.ProseMirror');

  if (!(editorSurface instanceof HTMLElement)) {
    throw new Error('Expected TipTap editor surface to be mounted');
  }

  return editorSurface;
}

describe('TiptapManuscriptEditor', () => {
  it('renders the full StarterKit toolbar surface supported by TipTap v2 StarterKit', async () => {
    render(<TiptapManuscriptEditor content="<p>Draft</p>" onChange={vi.fn()} />);

    const toolbar = await screen.findByRole('toolbar', { name: /manuscript formatting controls/i });
    const expectedButtons = [
      'Paragraph',
      'Heading 1',
      'Heading 2',
      'Heading 3',
      'Heading 4',
      'Heading 5',
      'Heading 6',
      'Bold',
      'Italic',
      'Strike',
      'Code',
      'Block quote',
      'Bullet list',
      'Ordered list',
      'Code block',
      'Horizontal rule',
      'Line break',
      'Undo',
      'Redo',
    ];

    expectedButtons.forEach((label) => {
      expect(within(toolbar).getByRole('button', { name: label })).toBeInTheDocument();
    });
  });

  it('updates active states for formatting controls and keeps focus in the editor', async () => {
    const user = userEvent.setup();
    render(<TiptapManuscriptEditor content="<p></p>" onChange={vi.fn()} />);

    const editorSurface = getEditorSurface();
    const headingTwoButton = await screen.findByRole('button', { name: 'Heading 2' });
    const boldButton = screen.getByRole('button', { name: 'Bold' });

    await user.click(editorSurface);
    expect(editorSurface).toHaveFocus();

    await user.click(headingTwoButton);
    await waitFor(() => expect(headingTwoButton).toHaveAttribute('aria-pressed', 'true'));
    await waitFor(() => expect(editorSurface).toHaveFocus());

    await user.click(boldButton);
    await waitFor(() => expect(boldButton).toHaveAttribute('aria-pressed', 'true'));
    await waitFor(() => expect(editorSurface).toHaveFocus());
  });

  it('disables toolbar actions and editor editing in read-only mode', async () => {
    const onChange = vi.fn();
    render(<TiptapManuscriptEditor content="<p>Locked draft</p>" disabled onChange={onChange} />);

    const toolbar = await screen.findByRole('toolbar', { name: /manuscript formatting controls/i });
    within(toolbar).getAllByRole('button').forEach((button) => {
      expect(button).toBeDisabled();
    });
    expect(getEditorSurface()).toHaveAttribute('contenteditable', 'false');

    await userEvent.click(screen.getByRole('button', { name: 'Bold' }));
    expect(onChange).not.toHaveBeenCalled();
  });

  it('propagates content changes through onChange', async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();
    render(<TiptapManuscriptEditor content="<p></p>" onChange={onChange} />);

    const editorSurface = getEditorSurface();
    await user.click(editorSurface);
    await user.type(editorSurface, 'Hello manuscript');

    await waitFor(() => expect(onChange).toHaveBeenLastCalledWith('<p>Hello manuscript</p>'));
  });

  it('syncs external content prop changes into the editor without remounting', async () => {
    const { rerender } = render(<TiptapManuscriptEditor content="<p>Original draft</p>" onChange={vi.fn()} />);

    await screen.findByText('Original draft');

    rerender(<TiptapManuscriptEditor content="<h3>Replacement draft</h3>" onChange={vi.fn()} />);

    await waitFor(() => expect(screen.getByText('Replacement draft')).toBeInTheDocument());
    expect(screen.queryByText('Original draft')).not.toBeInTheDocument();
  });

  it('supports hard breaks from the toolbar without losing typing continuity', async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();
    render(<TiptapManuscriptEditor content="<p></p>" onChange={onChange} />);

    const editorSurface = getEditorSurface();
    await user.click(editorSurface);
    await user.type(editorSurface, 'Line one');
    await user.click(screen.getByRole('button', { name: 'Line break' }));
    await user.type(editorSurface, 'Line two');

    await waitFor(() => expect(onChange).toHaveBeenLastCalledWith('<p>Line one<br>Line two</p>'));
    expect(editorSurface).toHaveFocus();
  });
});
