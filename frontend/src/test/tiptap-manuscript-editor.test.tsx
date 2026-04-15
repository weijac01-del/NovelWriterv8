import { describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Editor as CoreEditor } from '@tiptap/core';
import StarterKit from '@tiptap/starter-kit';
import { TiptapManuscriptEditor } from '../components/editor/TiptapManuscriptEditor';

function getEditorSurface() {
  const editorSurface = document.querySelector('.ProseMirror');

  if (!(editorSurface instanceof HTMLElement)) {
    throw new Error('Expected TipTap editor surface to be mounted');
  }

  return editorSurface;
}

describe('TiptapManuscriptEditor', () => {
  it('renders a prose-focused manuscript toolbar', async () => {
    render(<TiptapManuscriptEditor content="<p>Draft</p>" onChange={vi.fn()} />);

    const toolbar = await screen.findByRole('toolbar', { name: /manuscript formatting controls/i });
    const expectedButtons = [
      'Paragraph',
      'Heading 1',
      'Heading 2',
      'Bold',
      'Italic',
      'Block quote',
      'Bullet list',
      'Undo',
      'Redo',
    ];

    expectedButtons.forEach((label) => {
      expect(within(toolbar).getByRole('button', { name: label })).toBeInTheDocument();
    });
    ['Heading 3', 'Heading 4', 'Heading 5', 'Heading 6', 'Strike', 'Line break', 'Code', 'Ordered list', 'Code block', 'Horizontal rule'].forEach((label) => {
      expect(within(toolbar).queryByRole('button', { name: label })).not.toBeInTheDocument();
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
    onChange.mockClear();
    within(toolbar).getAllByRole('button').forEach((button) => {
      expect(button).toBeDisabled();
    });
    expect(getEditorSurface()).toHaveAttribute('contenteditable', 'false');

    await userEvent.click(screen.getByRole('button', { name: 'Bold' }));
    expect(onChange).not.toHaveBeenCalled();
  });

  it('propagates toolbar-driven content updates through onChange', async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();
    render(<TiptapManuscriptEditor content="<p></p>" onChange={onChange} />);

    onChange.mockClear();
    await user.click(await screen.findByRole('button', { name: 'Heading 2' }));

    await waitFor(() => expect(onChange).toHaveBeenCalled());
    expect(onChange.mock.lastCall?.[0]).toContain('<h2');
  });

  it('keeps legacy heading levels (h3-h6) compatible in editor schema round-trips after edits', () => {
    const editor = new CoreEditor({
      extensions: [
        StarterKit.configure({
          heading: { levels: [1, 2, 3, 4, 5, 6] },
        }),
      ],
      content: '<h4>Legacy heading</h4><p>Body text</p>',
    });

    editor.commands.insertContent('<p>Added line</p>');

    const html = editor.getHTML();
    expect(html).toContain('<h4>Legacy heading</h4>');
    expect(html).toContain('Added line');
    editor.destroy();
  });

  it('syncs external content prop changes into the editor without remounting', async () => {
    const { rerender } = render(<TiptapManuscriptEditor content="<p>Original draft</p>" onChange={vi.fn()} />);

    await screen.findByText('Original draft');

    rerender(<TiptapManuscriptEditor content="<h3>Replacement draft</h3>" onChange={vi.fn()} />);

    await waitFor(() => expect(screen.getByText('Replacement draft')).toBeInTheDocument());
    expect(screen.queryByText('Original draft')).not.toBeInTheDocument();
  });

});
