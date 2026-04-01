import { motion, useReducedMotion } from 'framer-motion';
import { NAVIGATION_ICONS } from '../../lib/icons/navigationIcons';

interface TopbarCommandTriggerProps {
  onClick: () => void;
}

export function TopbarCommandTrigger({ onClick }: TopbarCommandTriggerProps) {
  const reduceMotion = useReducedMotion();
  const CommandIcon = NAVIGATION_ICONS.command;

  return (
    <motion.button
      type="button"
      className="topbar-cmd-trigger shell-polish-focus"
      onClick={onClick}
      whileHover={reduceMotion ? undefined : { y: -1 }}
      whileTap={reduceMotion ? undefined : { scale: 0.99 }}
      aria-label="Open command palette"
      data-testid="cmd-palette-trigger"
    >
      <CommandIcon size={16} aria-hidden="true" />
      <span className="topbar-cmd-placeholder">Go to surface, search…</span>
      <kbd className="topbar-cmd-hint">⌘K</kbd>
    </motion.button>
  );
}
