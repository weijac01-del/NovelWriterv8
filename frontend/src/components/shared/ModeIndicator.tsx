/**
 * ModeIndicator — compact current-mode summary shown in page headers and context bars.
 *
 * Displays the current project workflow mode with a visual badge and
 * an optional mode description.  Supports an inline mode-transition
 * trigger when `onRequestTransition` is provided.
 */

import { useModeStore, resolveEffectiveMode, isModeSupported } from '../../store/modeStore';
import { formatWorkflowMode, formatWorkflowModeNote } from '../../utils/displayLabels';
import type { SupportedMode } from '../../types/api';

interface ModeIndicatorProps {
  /** Override the mode displayed (otherwise reads from modeStore). */
  mode?: string | null;
  /** Show the mode description note below the badge. */
  showNote?: boolean;
  /** Show a compact inline badge (no extra context). */
  compact?: boolean;
  /** Callback when the user clicks the mode badge to request a transition. */
  onRequestTransition?: () => void;
}

const MODE_BADGE_STYLES: Record<SupportedMode, string> = {
  hybrid: 'bg-blue-100 text-blue-800 border-blue-300',
  quick_draft: 'bg-amber-100 text-amber-800 border-amber-300',
};

const DEFERRED_BADGE_STYLE = 'bg-gray-100 text-gray-500 border-gray-300';

export default function ModeIndicator({
  mode: modeProp,
  showNote = false,
  compact = false,
  onRequestTransition,
}: ModeIndicatorProps) {
  const storeMode = useModeStore((s) => s.effectiveMode);
  const storedMode = useModeStore((s) => s.storedMode);
  const policy = useModeStore((s) => s.policy);

  const rawMode = modeProp ?? storedMode ?? storeMode;
  const effective = resolveEffectiveMode(rawMode);
  const supported = isModeSupported(rawMode);
  const label = supported
    ? formatWorkflowMode(effective)
    : (rawMode ? formatWorkflowMode(String(rawMode)) : 'Mode unavailable');
  const badgeStyle = supported
    ? MODE_BADGE_STYLES[effective] ?? MODE_BADGE_STYLES.hybrid
    : DEFERRED_BADGE_STYLE;

  if (compact) {
    return (
      <span
        className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${badgeStyle}`}
        title={policy?.description ?? formatWorkflowModeNote(supported ? effective : rawMode)}
        role="status"
        aria-label={`Workflow mode: ${label}`}
      >
        {label}
      </span>
    );
  }

  return (
    <div className="flex flex-col gap-1">
      <div className="flex items-center gap-2">
        <span
          className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${badgeStyle}`}
          role="status"
          aria-label={`Workflow mode: ${label}`}
        >
          {label}
        </span>
        {policy?.is_default && (
          <span className="text-xs text-gray-500">(default)</span>
        )}
        {!supported && (
          <span className="text-xs text-gray-400 italic">deferred</span>
        )}
        {onRequestTransition && (
          <button
            onClick={onRequestTransition}
            className="ml-1 text-xs text-blue-600 hover:text-blue-800 underline"
            aria-label="Change workflow mode"
          >
            Change
          </button>
        )}
      </div>
      {showNote && (
        <p className="text-xs text-gray-600 max-w-md">
          {policy?.description ?? formatWorkflowModeNote(supported ? effective : rawMode)}
        </p>
      )}
    </div>
  );
}
