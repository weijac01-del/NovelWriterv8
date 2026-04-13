/**
 * ModeAwareGuidance — shows mode-specific warnings, readiness info,
 * and action guidance based on the current project's workflow mode.
 *
 * Used in Workflow, Writing Studio, Planning Studio, and other
 * project-facing surfaces that benefit from mode-context awareness.
 */

import { useModeStore, isModeSupported } from '../../store/modeStore';
import { formatWorkflowMode } from '../../utils/displayLabels';
import type { ModeWarning, ModePolicyRecord, SupportedMode, WorkflowMode } from '../../types/api';

interface ModeAwareGuidanceProps {
  /** Mode warnings from the API (optional — falls back to policy-derived guidance). */
  warnings?: ModeWarning[];
  /** Whether to show the full guidance block or just warnings. */
  showGuidance?: boolean;
  /** Whether to show readiness-related info. */
  showReadiness?: boolean;
  /** Additional readiness blockers. */
  blockers?: string[];
  /** Whether drafting is ready. */
  draftingReady?: boolean;
}

const SEVERITY_STYLES: Record<string, { bg: string; text: string; icon: string }> = {
  blocking: { bg: 'bg-red-50 border-red-200', text: 'text-red-800', icon: '🛑' },
  warning: { bg: 'bg-amber-50 border-amber-200', text: 'text-amber-800', icon: '⚠️' },
  advisory: { bg: 'bg-blue-50 border-blue-200', text: 'text-blue-800', icon: 'ℹ️' },
  info: { bg: 'bg-blue-50 border-blue-200', text: 'text-blue-800', icon: 'ℹ️' },
};

function getModeGuidance(mode: SupportedMode, policy: ModePolicyRecord | null): string {
  if (!policy) return '';
  if (mode === 'quick_draft') {
    return 'Quick Draft enforces the strongest governance posture. Lock your Blueprint before drafting and resolve all stale documents.';
  }
  return 'Hybrid provides balanced governance. Approve your governing baseline and address recommended documents at your own pace.';
}

function getPostureDescription(policy: ModePolicyRecord | null): string[] {
  if (!policy) return [];
  const items: string[] = [];
  items.push(`Planning rigor: ${policy.planning_rigor}`);
  items.push(`Lock posture: ${policy.stronger_lock_posture ? 'Strongest' : 'Standard'}`);
  items.push(`Review tolerance: ${policy.review_tolerance}`);
  items.push(`Readiness threshold: ${policy.readiness_threshold}`);
  if (policy.lock_before_draft_required) {
    items.push('Blueprint must be locked before drafting');
  }
  return items;
}

export default function ModeAwareGuidance({
  warnings = [],
  showGuidance = true,
  showReadiness = false,
  blockers = [],
  draftingReady,
}: ModeAwareGuidanceProps) {
  const storedMode = useModeStore((s) => s.storedMode);
  const policy = useModeStore((s) => s.policy);
  const effectiveMode = isModeSupported(storedMode) ? storedMode : null;

  const guidance = effectiveMode ? getModeGuidance(effectiveMode, policy) : '';
  const posture = getPostureDescription(policy);
  const unavailableMessage = storedMode == null
    ? 'Mode details will appear here once the project settings finish loading.'
    : `${formatWorkflowMode(storedMode as WorkflowMode)} is planned for NovelWriter, but it is not available in the live product yet.`;

  return (
    <div className="space-y-2" data-testid="mode-aware-guidance">
      {/* Mode-specific warnings */}
      {warnings.map((w, i) => {
        const style = SEVERITY_STYLES[w.severity] ?? SEVERITY_STYLES.info;
        return (
          <div key={i} className={`border rounded-lg p-2.5 ${style.bg}`}>
            <p className={`text-xs ${style.text}`}>
              {style.icon} {w.message}
            </p>
          </div>
        );
      })}

      {/* Readiness blockers */}
      {showReadiness && !effectiveMode && (
        <div className="border rounded-lg p-2.5 bg-red-50 border-red-200">
          <p className="text-xs font-medium text-red-800">Mode details pending</p>
          <p className="text-xs text-red-700">{unavailableMessage}</p>
        </div>
      )}

      {showReadiness && effectiveMode && blockers.length > 0 && (
        <div className="border rounded-lg p-2.5 bg-amber-50 border-amber-200">
          <p className="text-xs font-medium text-amber-800 mb-1">
            Drafting Readiness — {formatWorkflowMode(effectiveMode)} Mode
          </p>
          <ul className="text-xs text-amber-700 space-y-0.5" style={{ paddingLeft: '1rem', listStyleType: 'disc' }}>
            {blockers.map((b, i) => (
              <li key={i}>{b}</li>
            ))}
          </ul>
        </div>
      )}

      {showReadiness && effectiveMode && draftingReady === true && blockers.length === 0 && (
        <div className="border rounded-lg p-2.5 bg-green-50 border-green-200">
          <p className="text-xs text-green-800">
            ✅ Drafting readiness satisfied for {formatWorkflowMode(effectiveMode)} mode.
          </p>
        </div>
      )}

      {/* General mode guidance */}
      {showGuidance && !effectiveMode && (
        <div className="border rounded-lg p-2.5 bg-red-50 border-red-200">
          <p className="text-xs font-medium text-red-700 mb-1">Mode details pending</p>
          <p className="text-xs text-red-700">{unavailableMessage}</p>
        </div>
      )}

      {showGuidance && effectiveMode && guidance && (
        <div className="border rounded-lg p-2.5 bg-gray-50 border-gray-200">
          <p className="text-xs font-medium text-gray-700 mb-1">
            {formatWorkflowMode(effectiveMode)} Mode Guidance
          </p>
          <p className="text-xs text-gray-600">{guidance}</p>
          {posture.length > 0 && (
            <ul className="text-xs text-gray-500 mt-1.5 space-y-0.5" style={{ paddingLeft: '1rem', listStyleType: 'disc' }}>
              {posture.map((p, i) => (
                <li key={i}>{p}</li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
