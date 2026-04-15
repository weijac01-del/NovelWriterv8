import { type MouseEvent, useEffect } from 'react';
import type { Editor } from '@tiptap/core';
import { EditorContent, useEditor } from '@tiptap/react';
import StarterKit from '@tiptap/starter-kit';
import Placeholder from '@tiptap/extension-placeholder';

interface TiptapManuscriptEditorProps {
  content: string;
  disabled?: boolean;
  onChange: (nextContent: string) => void;
  placeholder?: string;
  ariaLabel?: string;
}

interface ToolbarButtonConfig {
  label: string;
  visibleLabel: string;
  shortcut?: string;
  isActive?: (editor: Editor) => boolean;
  canRun: (editor: Editor) => boolean;
  run: (editor: Editor) => void;
}

interface ToolbarGroupConfig {
  label: string;
  buttons: ToolbarButtonConfig[];
}

const schemaHeadingLevels = [1, 2, 3, 4, 5, 6] as const;
const toolbarHeadingLevels = [1, 2] as const;

function preventToolbarFocus(event: MouseEvent<HTMLButtonElement>) {
  event.preventDefault();
}

export function TiptapManuscriptEditor({
  content,
  disabled,
  onChange,
  placeholder = 'Begin chapter prose…',
  ariaLabel = 'Manuscript editor',
}: TiptapManuscriptEditorProps) {
  const editor = useEditor({
    extensions: [
      StarterKit.configure({
        heading: {
          levels: [...schemaHeadingLevels],
        },
      }),
      Placeholder.configure({
        placeholder,
      }),
    ],
    content,
    editable: !disabled,
    editorProps: {
      attributes: {
        'aria-label': ariaLabel,
      },
    },
    onUpdate: ({ editor: instance }) => {
      onChange(instance.getHTML());
    },
  });

  useEffect(() => {
    editor?.setEditable(!disabled);
  }, [disabled, editor]);

  useEffect(() => {
    if (!editor || editor.getHTML() === content) return;
    editor.commands.setContent(content, false);
  }, [content, editor]);

  if (!editor) return null;

  const toolbarGroups: ToolbarGroupConfig[] = [
    {
      label: 'Text blocks',
      buttons: [
        {
          label: 'Paragraph',
          visibleLabel: 'P',
          shortcut: 'Mod+Alt+0',
          isActive: (instance) => instance.isActive('paragraph'),
          canRun: (instance) => instance.can().chain().focus().setParagraph().run(),
          run: (instance) => {
            instance.chain().focus().setParagraph().run();
          },
        },
        ...toolbarHeadingLevels.map((level) => ({
          label: `Heading ${level}`,
          visibleLabel: `H${level}`,
          shortcut: `Mod+Alt+${level}`,
          isActive: (instance: Editor) => instance.isActive('heading', { level }),
          canRun: (instance: Editor) => instance.can().chain().focus().toggleHeading({ level }).run(),
          run: (instance: Editor) => {
            instance.chain().focus().toggleHeading({ level }).run();
          },
        })),
      ],
    },
    {
      label: 'Inline styles',
      buttons: [
        {
          label: 'Bold',
          visibleLabel: 'Bold',
          shortcut: 'Mod+B',
          isActive: (instance) => instance.isActive('bold'),
          canRun: (instance) => instance.can().chain().focus().toggleBold().run(),
          run: (instance) => {
            instance.chain().focus().toggleBold().run();
          },
        },
        {
          label: 'Italic',
          visibleLabel: 'Italic',
          shortcut: 'Mod+I',
          isActive: (instance) => instance.isActive('italic'),
          canRun: (instance) => instance.can().chain().focus().toggleItalic().run(),
          run: (instance) => {
            instance.chain().focus().toggleItalic().run();
          },
        },
      ],
    },
    {
      label: 'Structure',
      buttons: [
        {
          label: 'Block quote',
          visibleLabel: 'Quote',
          shortcut: 'Mod+Shift+B',
          isActive: (instance) => instance.isActive('blockquote'),
          canRun: (instance) => instance.can().chain().focus().toggleBlockquote().run(),
          run: (instance) => {
            instance.chain().focus().toggleBlockquote().run();
          },
        },
        {
          label: 'Bullet list',
          visibleLabel: 'Bullets',
          shortcut: 'Mod+Shift+8',
          isActive: (instance) => instance.isActive('bulletList'),
          canRun: (instance) => instance.can().chain().focus().toggleBulletList().run(),
          run: (instance) => {
            instance.chain().focus().toggleBulletList().run();
          },
        },
      ],
    },
    {
      label: 'History',
      buttons: [
        {
          label: 'Undo',
          visibleLabel: 'Undo',
          shortcut: 'Mod+Z',
          canRun: (instance) => instance.can().chain().focus().undo().run(),
          run: (instance) => {
            instance.chain().focus().undo().run();
          },
        },
        {
          label: 'Redo',
          visibleLabel: 'Redo',
          shortcut: 'Shift+Mod+Z',
          canRun: (instance) => instance.can().chain().focus().redo().run(),
          run: (instance) => {
            instance.chain().focus().redo().run();
          },
        },
      ],
    },
  ];

  return (
    <div className={`manuscript-shell ${disabled ? 'is-readonly' : ''}`}>
      <div className="manuscript-toolbar" role="toolbar" aria-label="Manuscript formatting controls" aria-disabled={disabled ? 'true' : 'false'}>
        {toolbarGroups.map((group) => (
          <div key={group.label} className="manuscript-toolbar-group" role="group" aria-label={group.label}>
            {group.buttons.map((button) => {
              const isActive = button.isActive?.(editor) ?? false;
              const isUnavailable = Boolean(disabled) || !button.canRun(editor);
              const title = button.shortcut ? `${button.label} (${button.shortcut})` : button.label;

              return (
                <button
                  key={button.label}
                  type="button"
                  className={`btn btn-ghost btn-sm manuscript-toolbar-button ${isActive ? 'is-active' : ''}`}
                  aria-label={button.label}
                  aria-pressed={button.isActive ? isActive : undefined}
                  disabled={isUnavailable}
                  title={title}
                  onMouseDown={preventToolbarFocus}
                  onClick={() => {
                    if (isUnavailable) return;
                    button.run(editor);
                  }}
                >
                  {button.visibleLabel}
                </button>
              );
            })}
          </div>
        ))}
      </div>
      <EditorContent editor={editor} className={`manuscript-editor ${disabled ? 'is-readonly' : ''}`} />
    </div>
  );
}
