import { motion, useReducedMotion } from 'framer-motion';
import { useMemo } from 'react';
import { NAVIGATION_ICONS } from '../../lib/icons/navigationIcons';

interface TopbarCommandTriggerProps {
  onClick: () => void;
}

export function TopbarCommandTrigger({ onClick }: TopbarCommandTriggerProps) {
  const reduceMotion = useReducedMotion();
  const CommandIcon = NAVIGATION_ICONS.command;
  const shortcutHint = useMemo(() => {
    if (typeof window === 'undefined') {
      return 'Cmd/Ctrl+K';
    }

    const userAgentDataPlatform = (navigator as Navigator & { userAgentData?: { platform?: string } }).userAgentData?.platform;
    const platform = userAgentDataPlatform ?? navigator.platform ?? navigator.userAgent;

    return /(mac|iphone|ipad|ipod)/i.test(platform) ? '⌘K' : 'Ctrl+K';
  }, []);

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
      <span className="topbar-cmd-placeholder">Jump to pages or search projects…</span>
      <kbd className="topbar-cmd-hint">{shortcutHint}</kbd>
    </motion.button>
  );
}
