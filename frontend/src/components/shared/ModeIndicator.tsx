/**
 * ModeIndicator — compact current-mode summary shown in page headers and context bars.
 *
 * Displays the current project workflow mode with a visual badge and
 * an optional mode description.  Supports an inline mode-transition
 * trigger when `onRequestTransition` is provided.
 */

import { useModeStore, isModeSupported } from '../../store/modeStore';
import { formatWorkflowMode, formatWorkflowModeNote } from '../../utils/displayLabels';
import type { SupportedMode, WorkflowMode } from '../../types/api';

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
const UNKNOWN_BADGE_STYLE = 'bg-red-50 text-red-800 border-red-200';

function describeMode(rawMode: string | null | undefined): {
  label: string;
  badgeStyle: string;
  description: string;
  supported: boolean;
  isDefault: boolean;
} {
  if (!rawMode) {
    return {
      label: 'Mode details pending',
      badgeStyle: UNKNOWN_BADGE_STYLE,
      description: 'Mode details will appear here once the project settings finish loading.',
      supported: false,
      isDefault: false,
    };
  }
  if (isModeSupported(rawMode)) {
    const supportedMode = rawMode as SupportedMode;
    return {
      label: formatWorkflowMode(supportedMode),
      badgeStyle: MODE_BADGE_STYLES[supportedMode] ?? MODE_BADGE_STYLES.hybrid,
      description: formatWorkflowModeNote(supportedMode),
      supported: true,
      isDefault: supportedMode === 'hybrid',
    };
  }
  return {
    label: formatWorkflowMode(rawMode as WorkflowMode),
    badgeStyle: DEFERRED_BADGE_STYLE,
    description: `${formatWorkflowMode(rawMode)} is planned for NovelWriter, but it is not available in the live product yet.`,
    supported: false,
    isDefault: false,
  };
}

export default function ModeIndicator({
  mode: modeProp,
  showNote = false,
  compact = false,
  onRequestTransition,
}: ModeIndicatorProps) {
  const storeMode = useModeStore((s) => s.storedMode);
  const policy = useModeStore((s) => s.policy);
  const hydrated = useModeStore((s) => s.hydrated);

  const rawMode = modeProp ?? storeMode;
  const modeState = describeMode(rawMode);
  const description = hydrated && policy?.description ? policy.description : modeState.description;

  if (compact) {
    return (
      <span
        className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${modeState.badgeStyle}`}
        title={description}
        role="status"
        aria-label={`Workflow mode: ${modeState.label}`}
      >
        {modeState.label}
      </span>
    );
  }

  return (
    <div className="flex flex-col gap-1">
      <div className="flex items-center gap-2">
        <span
          className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${modeState.badgeStyle}`}
          role="status"
          aria-label={`Workflow mode: ${modeState.label}`}
        >
          {modeState.label}
        </span>
        {modeState.isDefault && (
          <span className="text-xs text-gray-500">(default)</span>
        )}
        {!modeState.supported && rawMode && (
          <span className="text-xs text-gray-400 italic">planned</span>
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
          {description}
        </p>
      )}
    </div>
  );
}
