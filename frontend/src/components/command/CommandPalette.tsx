import { useEffect, useMemo } from 'react';
import { Command as CommandPrimitive } from 'cmdk';
import { motion, useReducedMotion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { GLOBAL_NAV_ITEMS, PROJECT_NAV_ITEMS } from '../layout/navigationContract';
import { buildProjectPath } from '../../utils/projectRoutes';
import { CommandPaletteItem } from './CommandPaletteItem';

const COMMAND_PALETTE_HIDDEN_GLOBAL_PATHS = new Set(['/projects', '/new-project']);

class ResizeObserverNoop {
  observe() {}
  unobserve() {}
  disconnect() {}
}

interface CommandPaletteProps {
  isOpen: boolean;
  onClose: () => void;
  activeProjectId?: string | null;
  currentProjectTitle?: string;
}

export function CommandPalette({ isOpen, onClose, activeProjectId, currentProjectTitle }: CommandPaletteProps) {
  const navigate = useNavigate();
  const reduceMotion = useReducedMotion();

  useEffect(() => {
    if (typeof window === 'undefined') return;

    if (!('ResizeObserver' in window)) {
      (window as Window & { ResizeObserver?: typeof ResizeObserverNoop }).ResizeObserver = ResizeObserverNoop;
    }

    if (!(Element.prototype as Element & { scrollIntoView?: () => void }).scrollIntoView) {
      (Element.prototype as Element & { scrollIntoView: () => void }).scrollIntoView = () => {};
    }
  }, []);

  const projectContext = currentProjectTitle ?? activeProjectId ?? 'No active project';
  const hasActiveProject = Boolean(activeProjectId);

  const navigateTo = (to: string, projectScoped: boolean) => {
    if (projectScoped && !activeProjectId) {
      return;
    }
    const target = projectScoped ? buildProjectPath(to, activeProjectId) : to;
    navigate(target);
    onClose();
  };

  const projectItems = useMemo(() => (hasActiveProject ? PROJECT_NAV_ITEMS.map((item) => ({ ...item })) : []), [hasActiveProject]);
  const globalItems = useMemo(
    () => GLOBAL_NAV_ITEMS.filter((item) => !COMMAND_PALETTE_HIDDEN_GLOBAL_PATHS.has(item.to)),
    [],
  );

  if (!isOpen) return null;

  return (
    <motion.div
      className="shell-cmdk-overlay"
      initial={reduceMotion ? false : { opacity: 0 }}
      animate={reduceMotion ? { opacity: 1 } : { opacity: 1 }}
      onClick={onClose}
    >
      <motion.div
        className="shell-cmdk-dialog"
        data-testid="command-palette"
        initial={reduceMotion ? false : { opacity: 0, y: -8, scale: 0.98 }}
        animate={reduceMotion ? { opacity: 1 } : { opacity: 1, y: 0, scale: 1 }}
        transition={{ duration: 0.15 }}
        onClick={(event) => event.stopPropagation()}
      >
        <CommandPrimitive
          label="Command palette search"
          onKeyDown={(event) => {
            if (event.key === 'Escape') {
              event.preventDefault();
              onClose();
            }
          }}
          loop
        >
          <div className="shell-cmdk-input-wrap">
            <CommandPrimitive.Input className="shell-cmdk-input" placeholder="Search commands and destinations…" aria-label="Command palette search" autoFocus />
            <kbd>Esc</kbd>
          </div>

          <CommandPrimitive.List className="shell-cmdk-list">
            <CommandPrimitive.Empty className="shell-cmdk-empty">No matching destinations.</CommandPrimitive.Empty>

            <CommandPrimitive.Group heading="Global">
              {globalItems.map((item) => (
                <CommandPaletteItem
                  key={`global-${item.to}`}
                  icon={item.icon}
                  label={item.label}
                  description={item.tooltip}
                  keywords={[item.to]}
                  onSelect={() => navigateTo(item.to, false)}
                  testId={`cmd-item-global-${item.to}`}
                />
              ))}
            </CommandPrimitive.Group>

            {hasActiveProject && (
              <>
                <CommandPrimitive.Separator className="shell-cmdk-separator" />

                <CommandPrimitive.Group heading="Project">
                  {projectItems.map((item) => (
                    <CommandPaletteItem
                      key={`project-${item.to}`}
                      icon={item.icon}
                      label={item.label}
                      description={`Current project: ${projectContext}`}
                      keywords={[item.to, projectContext]}
                      onSelect={() => navigateTo(item.to, true)}
                      testId={`cmd-item-project-${item.to}`}
                    />
                  ))}
                </CommandPrimitive.Group>
              </>
            )}
          </CommandPrimitive.List>
        </CommandPrimitive>
      </motion.div>
    </motion.div>
  );
}
