import { useEffect } from 'react';
import { EditorContent, useEditor } from '@tiptap/react';
import StarterKit from '@tiptap/starter-kit';
import Placeholder from '@tiptap/extension-placeholder';

interface TiptapManuscriptEditorProps {
  content: string;
  disabled?: boolean;
  onChange: (nextContent: string) => void;
}

export function TiptapManuscriptEditor({ content, disabled, onChange }: TiptapManuscriptEditorProps) {
  const editor = useEditor({
    extensions: [
      StarterKit,
      Placeholder.configure({
        placeholder: 'Begin chapter prose…',
      }),
    ],
    content,
    editable: !disabled,
    onUpdate: ({ editor: instance }) => {
      onChange(instance.getHTML());
    },
  });

  useEffect(() => {
    if (!editor || editor.getHTML() === content) return;
    editor.commands.setContent(content, false);
  }, [content, editor]);

  if (!editor) return null;

  return (
    <div className="manuscript-shell">
      <div className="manuscript-toolbar" role="toolbar" aria-label="Manuscript formatting controls">
        <button type="button" className={`btn btn-ghost btn-sm ${editor.isActive('heading', { level: 1 }) ? 'is-active' : ''}`} onClick={() => editor.chain().focus().toggleHeading({ level: 1 }).run()}>
          H1
        </button>
        <button type="button" className={`btn btn-ghost btn-sm ${editor.isActive('heading', { level: 2 }) ? 'is-active' : ''}`} onClick={() => editor.chain().focus().toggleHeading({ level: 2 }).run()}>
          H2
        </button>
        <button type="button" className={`btn btn-ghost btn-sm ${editor.isActive('bold') ? 'is-active' : ''}`} onClick={() => editor.chain().focus().toggleBold().run()}>
          Bold
        </button>
        <button type="button" className={`btn btn-ghost btn-sm ${editor.isActive('italic') ? 'is-active' : ''}`} onClick={() => editor.chain().focus().toggleItalic().run()}>
          Italic
        </button>
        <button type="button" className={`btn btn-ghost btn-sm ${editor.isActive('bulletList') ? 'is-active' : ''}`} onClick={() => editor.chain().focus().toggleBulletList().run()}>
          Bullets
        </button>
        <button type="button" className={`btn btn-ghost btn-sm ${editor.isActive('blockquote') ? 'is-active' : ''}`} onClick={() => editor.chain().focus().toggleBlockquote().run()}>
          Quote
        </button>
      </div>
      <EditorContent editor={editor} className="manuscript-editor" />
    </div>
  );
}
