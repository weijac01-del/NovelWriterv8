import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { GLOBAL_NAV_ITEMS, PROJECT_NAV_ITEMS } from './navigationContract';
import { buildProjectPath } from '../../utils/projectRoutes';

export interface CommandItem {
  id: string;
  label: string;
  description: string;
  group: string;
  icon: string;
  action: () => void;
}

type CommandEntry =
  | { type: 'group'; label: string; key: string }
  | { type: 'item'; cmd: CommandItem; flatIndex: number };

interface CommandPaletteProps {
  isOpen: boolean;
  onClose: () => void;
  activeProjectId?: string | null;
  currentProjectTitle?: string | null;
}

export function CommandPalette({
  isOpen,
  onClose,
  activeProjectId,
  currentProjectTitle,
}: CommandPaletteProps) {
  const navigate = useNavigate();
  const [query, setQuery] = useState('');
  const [selectedIndex, setSelectedIndex] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);
  const listRef = useRef<HTMLDivElement>(null);

  /** Reset query and selection each time the palette opens; focus input. */
  useEffect(() => {
    if (isOpen) {
      setQuery('');
      setSelectedIndex(0);
      // Defer to let the DOM become visible before focusing.
      const t = setTimeout(() => inputRef.current?.focus(), 0);
      return () => clearTimeout(t);
    }
  }, [isOpen]);

  /** All possible commands derived from nav contract + project context. */
  const allCommands = useMemo<CommandItem[]>(() => {
    const cmds: CommandItem[] = [];

    if (activeProjectId) {
      PROJECT_NAV_ITEMS.forEach((item) => {
        cmds.push({
          id: `project-${item.to}`,
          label: item.label,
          description: currentProjectTitle
            ? `${item.label} — ${currentProjectTitle}`
            : item.label,
          group: 'Project',
          icon: item.icon,
          action: () => {
            navigate(buildProjectPath(item.to, activeProjectId));
            onClose();
          },
        });
      });
    }

    GLOBAL_NAV_ITEMS.forEach((item) => {
      cmds.push({
        id: `global-${item.to}`,
        label: item.label,
        description: item.tooltip,
        group: 'Global',
        icon: item.icon,
        action: () => {
          navigate(item.to);
          onClose();
        },
      });
    });

    return cmds;
  }, [activeProjectId, currentProjectTitle, navigate, onClose]);

  /** Filter commands by query. */
  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return allCommands;
    return allCommands.filter(
      (cmd) =>
        cmd.label.toLowerCase().includes(q) ||
        cmd.description.toLowerCase().includes(q) ||
        cmd.group.toLowerCase().includes(q),
    );
  }, [allCommands, query]);

  /** Reset selection whenever query changes. */
  useEffect(() => {
    setSelectedIndex(0);
  }, [query]);

  /** Scroll selected item into view. */
  useEffect(() => {
    const list = listRef.current;
    if (!list) return;
    const selected = list.querySelector<HTMLElement>('[data-selected="true"]');
    if (selected && typeof selected.scrollIntoView === 'function') {
      selected.scrollIntoView({ block: 'nearest' });
    }
  }, [selectedIndex]);

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      if (filtered.length === 0) {
        if (e.key === 'Escape') {
          e.preventDefault();
          onClose();
        }
        return;
      }
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        setSelectedIndex((i) => Math.min(i + 1, filtered.length - 1));
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        setSelectedIndex((i) => Math.max(i - 1, 0));
      } else if (e.key === 'Enter') {
        e.preventDefault();
        filtered[selectedIndex]?.action();
      } else if (e.key === 'Escape') {
        e.preventDefault();
        onClose();
      }
    },
    [filtered, selectedIndex, onClose],
  );

  /** Build flat entry list with group headers interspersed. */
  const entries = useMemo<CommandEntry[]>(() => {
    const groups: Map<string, CommandItem[]> = new Map();
    filtered.forEach((cmd) => {
      const bucket = groups.get(cmd.group) ?? [];
      bucket.push(cmd);
      groups.set(cmd.group, bucket);
    });

    const result: CommandEntry[] = [];
    let flatIndex = 0;
    groups.forEach((items, group) => {
      result.push({ type: 'group', label: group, key: `group-${group}` });
      items.forEach((cmd) => {
        result.push({ type: 'item', cmd, flatIndex: flatIndex++ });
      });
    });
    return result;
  }, [filtered]);

  if (!isOpen) return null;

  return (
    <div
      className="cmd-palette-overlay"
      role="dialog"
      aria-modal="true"
      aria-label="Command palette"
      onClick={onClose}
      data-testid="command-palette-overlay"
    >
      <div
        className="cmd-palette"
        onClick={(e) => e.stopPropagation()}
        data-testid="command-palette"
      >
        {/* Search input */}
        <div className="cmd-palette-search">
          <span className="cmd-palette-search-icon" aria-hidden="true">⌘</span>
          <input
            ref={inputRef}
            type="text"
            className="cmd-palette-input"
            placeholder="Go to surface, search…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={handleKeyDown}
            autoComplete="off"
            spellCheck={false}
            role="combobox"
            aria-label="Command palette search"
            aria-expanded={filtered.length > 0}
            aria-autocomplete="list"
          />
          <kbd className="cmd-palette-esc-hint">Esc</kbd>
        </div>

        {/* Results */}
        <div
          ref={listRef}
          className="cmd-palette-results"
          role="listbox"
          aria-label="Commands"
        >
          {entries.length === 0 && (
            <div className="cmd-palette-empty">No matching commands</div>
          )}
          {entries.map((entry) => {
            if (entry.type === 'group') {
              return (
                <div
                  key={entry.key}
                  className="cmd-palette-group-label"
                  role="presentation"
                  aria-hidden="true"
                >
                  {entry.label}
                </div>
              );
            }
            const { cmd, flatIndex } = entry;
            const isSelected = flatIndex === selectedIndex;
            return (
              <div
                key={cmd.id}
                className={`cmd-palette-item${isSelected ? ' selected' : ''}`}
                role="option"
                aria-selected={isSelected}
                data-selected={isSelected ? 'true' : undefined}
                onMouseEnter={() => setSelectedIndex(flatIndex)}
                onClick={cmd.action}
                data-testid={`cmd-item-${cmd.id}`}
              >
                <span className="cmd-palette-item-icon" aria-hidden="true">
                  {cmd.icon}
                </span>
                <span className="cmd-palette-item-label">{cmd.label}</span>
                <span className="cmd-palette-item-desc">{cmd.description}</span>
              </div>
            );
          })}
        </div>

        {/* Footer hint */}
        <div className="cmd-palette-footer">
          <span><kbd>↑</kbd><kbd>↓</kbd> navigate</span>
          <span><kbd>↵</kbd> open</span>
          <span><kbd>Esc</kbd> close</span>
        </div>
      </div>
    </div>
  );
}
